#!/usr/bin/env python3
"""OGv2 Gold Wave 1+2 — Worker G34: gothic-manor Terrains, Gargoyle Gate & Iron Fence.

Standalone self-contained Python(Pillow) pixel-art generator producing ONLY these 6
Gold Standard 16px-grid 3/4 top-down sprites strictly locked to
`harness/object-gen-v2/palettes/gothic-manor.json` (`pv=0`, `av=0`, `pure_black=0`):

  1. gm-w12-ter-cobble-dark.png     (4x4 = 64x64px, terrain, 100% opaque, mod-64 seamless)
  2. gm-w12-ter-graveyard-soil.png  (4x4 = 64x64px, terrain, 100% opaque, mod-64 seamless)
  3. gm-w12-ter-dead-lawn.png       (4x4 = 64x64px, terrain, 100% opaque, mod-64 seamless)
  4. gm-w12-ter-manor-parquet.png   (4x4 = 64x64px, terrain, 100% opaque, mod-64 seamless)
  5. gm-w12-wrought-iron-gate.png   (6x4 = 96x64px, structure)
  6. gm-w12-stone-iron-fence-h.png  (4x2 = 64x32px, structure, horizontally x-mod-64 seamless)
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
DEFAULT_STAGE_TER_DIR = ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g34_ter"
DEFAULT_STAGE_STR_DIR = ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g34_str"

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Standalone Locked Palette Loader & Perceptual OKLab / Seam Self-Validator
# ==============================================================================

def _parse_hex_rgb(hex_str: str) -> RGB:
    s = hex_str.strip()
    if len(s) != 7 or not s.startswith("#"):
        raise ValueError(f"Invalid hex color in palette: {hex_str!r}")
    rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
    if rgb == (0, 0, 0):
        raise ValueError("Pure black #000000 is forbidden")
    return rgb


def load_fable_ramps(palette_path: Path) -> tuple[dict[str, list[RGBA]], set[RGB]]:
    """Load exact locked ramps from gothic-manor.json plus semantic Gothic aliases."""
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    raw_ramps = data["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[RGB] = set()

    for name, hex_list in raw_ramps.items():
        tones: list[RGBA] = []
        for hx in hex_list:
            r, g, b = _parse_hex_rgb(hx)
            allowed_rgb.add((r, g, b))
            tones.append((r, g, b, 255))
        ramps[name] = tones

    # Semantic Gothic aliases composed strictly of locked gothic-manor.json entries:
    ramps["slate"] = [
        ramps["asphalt"][0],   # 0: #1c1a2c (L=22.9) material-colored [0] soft contour
        ramps["pavement"][0],  # 1: #2a2640 (L=28.6) deep night-slate shadow
        ramps["pavement"][1],  # 2: #403a56 (L=36.7) dark slate ashlar shadow
        ramps["pavement"][2],  # 3: #5a546c (L=46.1) mid dressed slate block
        ramps["pavement"][3],  # 4: #767084 (L=55.8) upper slate highlight
        ramps["pavement"][4],  # 5: #948e98 (L=65.5) moonlit slate bevel
        ramps["ibushi"][6],    # 6: #bdbcb6 (L=79.4) pale weathered stone arris
    ]
    ramps["brass"] = [
        ramps["yellow"][0],    # 0: #4a3020 (L=33.6) material-colored [0] dark bronze contour
        ramps["yellow"][1],    # 1: #7a5420 (L=47.7) tarnished antique brass shadow
        ramps["yellow"][2],    # 2: #aa8024 (L=62.5) rich gilded brass midtone
        ramps["yellow"][3],    # 3: #d4ac38 (L=76.1) bright burnished gold
        ramps["yellow"][4],    # 4: #ecd060 (L=86.0) specular brass finial glint
        ramps["yellow"][5],    # 5: #f8eca0 (L=93.5) pinpoint lantern/gilding spark
    ]

    for alias_name in ("slate", "brass"):
        for r, g, b, _ in ramps[alias_name]:
            assert (r, g, b) in allowed_rgb, f"Alias {alias_name} leaked non-palette color"

    return ramps, allowed_rgb


def rgb_to_oklab_l100(r: int, g: int, b: int) -> float:
    """Compute perceptual OKLab L*100 matching objectgen_v2.palette."""
    def _lin(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    rl, gl, bl = _lin(r), _lin(g), _lin(b)
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0


@dataclass(frozen=True)
class LocalAudit:
    name: str
    width: int
    height: int
    opaque_pixels: int
    unique_colors: int
    dl_span: float
    adj_dl: float
    seam_x_dl: float
    seam_y_dl: float
    palette_violations: int
    alpha_violations: int
    pure_black: int


def audit_image(
    name: str,
    im: Image.Image,
    allowed_rgb: set[RGB],
    *,
    is_terrain: bool = False,
    check_x_wrap: bool = False,
) -> LocalAudit:
    """Self-audit binary alpha, locked palette, OKLab dL/adj, and wrap seams."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    pix = rgba.load()
    opaque = 0
    pal_v = 0
    alp_v = 0
    blk = 0
    colors: set[RGB] = set()
    l_cache: dict[RGB, float] = {}
    l_grid: list[list[float | None]] = [[None] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                alp_v += 1
            elif a == 255:
                opaque += 1
                rgb = (r, g, b)
                colors.add(rgb)
                if rgb == (0, 0, 0):
                    blk += 1
                if rgb not in allowed_rgb:
                    pal_v += 1
                lv = l_cache.get(rgb)
                if lv is None:
                    lv = rgb_to_oklab_l100(r, g, b)
                    l_cache[rgb] = lv
                l_grid[y][x] = lv

    dl_span = (max(l_cache.values()) - min(l_cache.values())) if l_cache else 0.0

    adj_sum = 0.0
    adj_cnt = 0
    for y in range(h):
        for x in range(w):
            lv = l_grid[y][x]
            if lv is None:
                continue
            if x + 1 < w and l_grid[y][x + 1] is not None:
                adj_sum += abs(lv - l_grid[y][x + 1])  # type: ignore[operator]
                adj_cnt += 1
            if y + 1 < h and l_grid[y + 1][x] is not None:
                adj_sum += abs(lv - l_grid[y + 1][x])  # type: ignore[operator]
                adj_cnt += 1
    adj_dl = (adj_sum / adj_cnt) if adj_cnt else 0.0

    seam_x_sum = 0.0
    seam_x_cnt = 0
    for y in range(h):
        l0 = l_grid[y][0]
        l1 = l_grid[y][w - 1]
        if (l0 is None) != (l1 is None) and check_x_wrap:
            seam_x_sum += 50.0
            seam_x_cnt += 1
        elif l0 is not None and l1 is not None:
            seam_x_sum += abs(l0 - l1)
            seam_x_cnt += 1
    seam_x_dl = (seam_x_sum / seam_x_cnt) if seam_x_cnt else 0.0

    seam_y_sum = 0.0
    seam_y_cnt = 0
    for x in range(w):
        t0 = l_grid[0][x]
        t1 = l_grid[h - 1][x]
        if t0 is not None and t1 is not None:
            seam_y_sum += abs(t0 - t1)
            seam_y_cnt += 1
    seam_y_dl = (seam_y_sum / seam_y_cnt) if seam_y_cnt else 0.0

    assert pal_v == 0, f"{name}: palette_violations={pal_v}"
    assert alp_v == 0, f"{name}: alpha_violations={alp_v}"
    assert blk == 0, f"{name}: pure_black={blk}"
    if is_terrain:
        assert opaque == w * h, f"{name}: terrain must be 100% opaque ({opaque}/{w * h})"
        assert dl_span <= 18.0, f"{name}: terrain dL={dl_span:.2f} exceeds 18.0"
        assert adj_dl <= 2.8, f"{name}: terrain adj={adj_dl:.2f} exceeds 2.8"
        assert seam_x_dl <= 3.4, f"{name}: X seam jump {seam_x_dl:.2f} too harsh"
        assert seam_y_dl <= 3.4, f"{name}: Y seam jump {seam_y_dl:.2f} too harsh"
    if check_x_wrap:
        for y in range(h):
            assert pix[0, y][3] == pix[w - 1, y][3], f"{name}: X-wrap alpha mismatch at y={y}"

    return LocalAudit(
        name=name,
        width=w,
        height=h,
        opaque_pixels=opaque,
        unique_colors=len(colors),
        dl_span=dl_span,
        adj_dl=adj_dl,
        seam_x_dl=seam_x_dl,
        seam_y_dl=seam_y_dl,
        palette_violations=pal_v,
        alpha_violations=alp_v,
        pure_black=blk,
    )


# ==============================================================================
# Deterministic Hash, Toroidal Brush Grain & Pixel-Art Canvases
# ==============================================================================

def h32(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash; callers pass wrapped coordinates for periodic domains."""
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def toroidal_brush_field(w: int, h: int, seed: int, rx: int = 3, ry: int = 1) -> list[list[float]]:
    """Separable triangular-kernel toroidal field in [-1, 1] producing 2-5px pixel runs."""
    raw = [[(h32(x % w, y % h, seed) / 2147483647.5) - 1.0 for x in range(w)] for y in range(h)]
    horiz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                wsum += wt
            horiz[y][x] = acc / wsum

    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc = 0.0
            wsum = 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * horiz[(y + dy) % h][x]
                wsum += wt
            out[y][x] = acc / wsum
    return out


class ToroidalTerrainCanvas:
    """Full-bleed 64x64 toroidal-seamless (`mod 64` in X & Y) terrain pixel canvas."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[RGBA]], base: RGBA) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.im = Image.new("RGBA", (w, h), base)
        self.pix = self.im.load()

    def set_wrap(self, x: int, y: int, col: RGBA) -> None:
        self.pix[x % self.w, y % self.h] = col

    def stamp_wrap(self, cx: int, cy: int, offsets: Sequence[tuple[int, int, RGBA]]) -> None:
        for dx, dy, col in offsets:
            self.pix[(cx + dx) % self.w, (cy + dy) % self.h] = col

    def hrun_wrap(self, x: int, y: int, length: int, col: RGBA) -> None:
        yy = y % self.h
        for i in range(length):
            self.pix[(x + i) % self.w, yy] = col

    def cushion_oklab_jumps(
        self,
        palette_ladder: Sequence[RGBA],
        max_dl_jump: float = 7.2,
        passes: int = 3,
    ) -> None:
        """Soften abrupt single-pixel lightness jumps using intermediate ladder tones."""
        ordered = sorted(palette_ladder, key=lambda rgba: rgb_to_oklab_l100(rgba[0], rgba[1], rgba[2]))
        l_vals = [rgb_to_oklab_l100(c[0], c[1], c[2]) for c in ordered]

        def nearest_idx(col: RGBA) -> int:
            lv = rgb_to_oklab_l100(col[0], col[1], col[2])
            best_i = 0
            best_d = 999.0
            for idx, tv in enumerate(l_vals):
                if ordered[idx] == col:
                    return idx
                d = abs(lv - tv)
                if d < best_d:
                    best_d = d
                    best_i = idx
            return best_i

        for _ in range(passes):
            edits: list[tuple[int, int, RGBA]] = []
            for y in range(self.h):
                for x in range(self.w):
                    cur = self.pix[x, y]
                    cur_l = rgb_to_oklab_l100(cur[0], cur[1], cur[2])
                    nbrs = (
                        self.pix[(x + 1) % self.w, y],
                        self.pix[(x - 1) % self.w, y],
                        self.pix[x, (y + 1) % self.h],
                        self.pix[x, (y - 1) % self.h],
                    )
                    max_n_l = max(rgb_to_oklab_l100(n[0], n[1], n[2]) for n in nbrs)
                    min_n_l = min(rgb_to_oklab_l100(n[0], n[1], n[2]) for n in nbrs)
                    if max_n_l - cur_l > max_dl_jump:
                        target_l = max_n_l - max_dl_jump * 0.82
                        ci = nearest_idx(cur)
                        while ci + 1 < len(ordered) and l_vals[ci] < target_l:
                            ci += 1
                        edits.append((x, y, ordered[ci]))
                    elif cur_l - min_n_l > max_dl_jump:
                        target_l = min_n_l + max_dl_jump * 0.82
                        ci = nearest_idx(cur)
                        while ci - 1 >= 0 and l_vals[ci] > target_l:
                            ci -= 1
                        edits.append((x, y, ordered[ci]))
            if not edits:
                break
            for x, y, col in edits:
                self.pix[x, y] = col


class PixelCanvas:
    """Strict binary-alpha (`alpha in {0, 255}`) pixel-art canvas for 3/4 structures."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[RGBA]], *, wrap_x: bool = False) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.wrap_x = wrap_x
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        tones = self.ramps[ramp]
        i = 0 if idx < 0 else (len(tones) - 1 if idx >= len(tones) else idx)
        return tones[i]

    def _map_xy(self, x: int, y: int) -> tuple[int, int] | None:
        if not (0 <= y < self.h):
            return None
        if self.wrap_x:
            return (x % self.w, y)
        return (x, y) if (0 <= x < self.w) else None

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        pt = self._map_xy(x, y)
        if pt is not None:
            self.pix[pt[0], pt[1]] = self.c(ramp, idx)

    def raw_px(self, x: int, y: int, col: RGBA) -> None:
        pt = self._map_xy(x, y)
        if pt is not None:
            self.pix[pt[0], pt[1]] = col

    def clear(self, x: int, y: int) -> None:
        pt = self._map_xy(x, y)
        if pt is not None:
            self.pix[pt[0], pt[1]] = TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        col = self.c(ramp, idx)
        for x in range(x0, x1 + 1):
            self.raw_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.c(ramp, idx)
        for y in range(y0, y1 + 1):
            self.raw_px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.c(ramp, idx)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.raw_px(x, y, col)

    def draw_ascii_map(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        legend: dict[str, tuple[str, int] | None],
        *,
        flip_x: bool = False,
    ) -> None:
        """Blit a bespoke hand-authored ASCII pixel sprite with optional X mirror."""
        for dy, row in enumerate(rows):
            chars = row[::-1] if flip_x else row
            for dx, ch in enumerate(chars):
                if ch in (".", " "):
                    continue
                spec = legend.get(ch)
                if spec is not None:
                    self.px(ox + dx, oy + dy, spec[0], spec[1])


# ==============================================================================
# SPRITE 1: gm-w12-ter-cobble-dark.png (64x64, terrain)
# Wet night-mist Gothic courtyard staggered 8px dark slate flagstones
# ==============================================================================

def build_ter_cobble_dark(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """64x64 toroidal wet night-mist Gothic courtyard staggered 8px dark slate flagstones."""
    j_deep = ramps["kuro"][2]      # #2f2e42 L=31.1 deep wet T-joint crevice
    j_seam = ramps["tarmac"][1]    # #3a3848 L=34.9 dark slate mortar seam
    s_viol = ramps["pavement"][1]  # #403a56 L=36.7 night-violet slate shadow
    m_dark = ramps["moss"][1]      # #3a4526 L=37.2 damp dark mortar moss
    s_warm = ramps["stone"][1]     # #4a3a52 L=37.5 weathered manor stone pocket
    s_low = ramps["tarmac"][2]     # #434151 L=38.4 dark slate lower-mid face
    s_cool = ramps["kuro"][3]      # #414257 L=38.7 cool wet blue-slate slab
    s_mid = ramps["tarmac"][3]     # #4c4a5a L=41.7 primary dressed Gothic flagstone
    s_up = ramps["tarmac"][4]      # #565464 L=45.4 damp mist sheen shoulder
    s_wet = ramps["kuro"][4]       # #575a6c L=47.2 moonlight wet top-lip glint
    m_tip = ramps["moss"][2]       # #566432 L=47.9 tiny damp moss tip

    tc = ToroidalTerrainCanvas(64, 64, ramps, s_mid)

    courses: list[tuple[int, list[int]]] = [
        (5, [22, 18, 24]),
        (16, [20, 24, 20]),
        (29, [24, 16, 24]),
        (10, [18, 22, 24]),
        (23, [22, 22, 20]),
        (3, [20, 18, 26]),
        (15, [24, 20, 20]),
        (27, [18, 26, 20]),
    ]

    mist_grain = toroidal_brush_field(64, 64, seed=3401, rx=3, ry=1)
    sheen_pool = toroidal_brush_field(64, 64, seed=3409, rx=4, ry=2)

    for y in range(64):
        ry = (y - 3) % 64
        ci = ry // 8
        sy = ry % 8
        x_off, widths = courses[ci]

        for x in range(64):
            rx = (x - x_off) % 64
            si = 0
            sx = rx
            for idx, sw in enumerate(widths):
                if sx < sw:
                    si = idx
                    break
                sx -= sw
            sw = widths[si]

            slab_seed = h32(ci, si, 911)
            slab_family = slab_seed % 5
            gv = mist_grain[y][x]
            sv = sheen_pool[y][x]

            if sy == 7:
                if sx in (0, sw - 1):
                    col = j_deep
                elif sx in (1, sw - 2):
                    col = j_seam
                else:
                    col = j_seam if gv < 0.24 else s_low
            elif sx == 0:
                if sy in (0, 6):
                    col = j_deep if (slab_seed & 1) == 0 else j_seam
                else:
                    col = j_seam if gv < 0.30 else s_viol
            elif sx == sw - 1:
                if sy in (0, 6):
                    col = j_seam
                else:
                    col = s_low if gv > -0.15 else s_viol
            elif sy == 0:
                lip_start = 2 + (slab_seed % 3)
                lip_end = sw - 2 - ((slab_seed >> 3) % 4)
                if lip_start <= sx <= lip_end and sv > -0.08:
                    col = s_wet if (gv > 0.04 or sv > 0.16) else s_up
                elif sx in (1, sw - 2):
                    col = s_low
                else:
                    col = s_up if gv > -0.05 else s_mid
            elif sy == 6:
                if sx in (1, sw - 2):
                    col = j_seam if gv < -0.22 else s_viol
                else:
                    col = s_low if gv < 0.22 else s_mid
            else:
                if slab_family == 0:
                    if sv > 0.24 and sy in (1, 2):
                        col = s_up
                    elif gv > 0.12:
                        col = s_mid
                    elif gv < -0.20:
                        col = s_viol
                    else:
                        col = s_cool
                elif slab_family == 1:
                    if gv > 0.24 and sy <= 2:
                        col = s_up
                    elif gv > -0.08:
                        col = s_mid
                    elif gv < -0.26:
                        col = s_viol
                    else:
                        col = s_warm
                elif slab_family == 2:
                    if sy == 1 and 3 <= sx <= sw - 4 and sv > 0.02:
                        col = s_up
                    elif gv > -0.16:
                        col = s_mid
                    else:
                        col = s_low
                elif slab_family == 3:
                    if sv > 0.20 and 3 <= sx <= sw - 4:
                        col = s_mid
                    elif gv > 0.18:
                        col = s_mid
                    elif gv > -0.18:
                        col = s_cool
                    else:
                        col = s_low
                else:
                    if gv > 0.22:
                        col = s_up
                    elif gv < -0.22:
                        col = s_low
                    else:
                        col = s_mid

            tc.pix[x, y] = col

    # Subtle weathered hairline stone cracks & damp rain-mist sheen runs
    fissures: list[tuple[int, int, list[tuple[int, int, RGBA]]]] = [
        (11, 7, [(0, 0, j_seam), (1, 0, s_low), (1, 1, j_seam), (2, 1, s_low), (3, 2, s_viol)]),
        (43, 23, [(0, 0, s_low), (1, 1, j_seam), (2, 1, j_seam), (3, 2, s_low)]),
        (24, 39, [(0, 0, j_seam), (1, 0, j_seam), (2, 1, s_low), (2, 2, s_viol)]),
        (55, 54, [(0, 0, s_low), (1, 0, j_seam), (2, 1, j_seam), (3, 1, s_low)]),
    ]
    for fx, fy, pts in fissures:
        tc.stamp_wrap(fx, fy, pts)

    for gx, gy, glen in ((8, 5, 4), (36, 13, 5), (51, 21, 4), (18, 29, 5), (46, 37, 4), (4, 45, 4), (30, 53, 5), (58, 61, 4)):
        tc.set_wrap(gx - 1, gy, s_up)
        tc.hrun_wrap(gx, gy, glen, s_wet)
        tc.set_wrap(gx + glen, gy, s_up)
        tc.hrun_wrap(gx, gy + 1, glen, s_up)

    # Damp moss hints nestled into mortar T-intersections
    for ci, (x_off, widths) in enumerate(courses):
        jy = (3 + ci * 8 + 7) % 64
        acc_x = x_off
        for si, sw in enumerate(widths):
            acc_x = (acc_x + sw) % 64
            if ((ci * 3 + si * 5) % 3) == 0:
                tc.stamp_wrap(
                    acc_x,
                    jy,
                    [
                        (-1, 0, m_dark), (0, 0, m_dark),
                        (1, 0, m_tip if (ci + si) % 2 == 0 else m_dark),
                        (0, -1, m_dark), (-2, 0, s_low), (2, 0, s_low),
                    ],
                )

    tc.cushion_oklab_jumps(
        [j_deep, j_seam, s_viol, m_dark, s_warm, s_low, s_cool, s_mid, s_up, s_wet, m_tip],
        max_dl_jump=9.6,
        passes=1,
    )
    return tc.im


# ==============================================================================
# SPRITE 2: gm-w12-ter-graveyard-soil.png (64x64, terrain)
# Damp packed cemetery earth with pebble flecks, rootlets & damp hollows
# ==============================================================================

def build_ter_graveyard_soil(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """64x64 toroidal damp packed Gothic cemetery earth (`soil`/`wood`/`stone`)."""
    e_hollow = ramps["wood"][2]       # #4a2e2c L=33.5 deep damp hollow
    e_clay = ramps["stone"][1]        # #4a3a52 L=37.5 cool damp cemetery clay
    p_shale = ramps["flagstone"][1]   # #44443e L=38.5 dark buried shale chip
    e_peat = ramps["darkwood"][4]     # #5c3a30 L=38.6 damp dark peat-loam pocket
    e_cool = ramps["cedar"][1]        # #5a3b38 L=38.7 cool trodden earth shadow
    e_base = ramps["soil"][2]         # #604034 L=40.5 primary damp packed earth
    e_humus = ramps["wood"][3]        # #633f2e L=40.5 warm decomposed bark humus
    e_ridge = ramps["darkwood"][5]    # #744e3c L=46.1 compacted path ridge
    p_grey = ramps["flagstone"][2]    # #605f52 L=48.2 weathered grey pebble
    r_fiber = ramps["wood"][4]        # #7e5536 L=48.7 creeping fine rootlet fiber
    e_lit = ramps["soil"][3]          # #7e5c44 L=50.4 top-lit packed soil ridge
    p_stone = ramps["stone"][2]       # #6d6363 L=50.9 pale damp limestone pebble

    tc = ToroidalTerrainCanvas(64, 64, ramps, e_base)
    macro = toroidal_brush_field(64, 64, seed=3421, rx=5, ry=3)
    crumb = toroidal_brush_field(64, 64, seed=3427, rx=3, ry=1)
    hue_weave = toroidal_brush_field(64, 64, seed=3433, rx=4, ry=2)

    for y in range(64):
        swell = 0.22 * math.sin(2.0 * math.pi * y / 64.0)
        for x in range(64):
            path_wave = 0.20 * math.cos(2.0 * math.pi * (x - y) / 64.0) + 0.12 * swell
            v = 0.52 * macro[y][x] + 0.36 * crumb[y][x] + path_wave
            hw = hue_weave[y][x]
            if v < -0.26:
                col = e_hollow
            elif v < -0.12:
                col = e_clay if hw < -0.06 else (e_peat if hw < 0.12 else e_cool)
            elif v < 0.08:
                col = e_base if hw >= -0.04 else e_humus
            elif v < 0.24:
                col = e_ridge
            else:
                col = e_lit
            tc.pix[x, y] = col

    for hx, hy, rx, ry in ((11, 10, 5, 3), (42, 18, 6, 3), (24, 34, 5, 2), (55, 44, 6, 3), (15, 54, 5, 3), (37, 58, 4, 2)):
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                nd = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
                if nd <= 0.48:
                    tc.set_wrap(hx + dx, hy + dy, e_hollow)
                elif nd <= 0.92:
                    tc.set_wrap(hx + dx, hy + dy, e_clay if (dx + dy) % 2 == 0 else e_peat)
                elif nd <= 1.32 and dy >= 1:
                    tc.set_wrap(hx + dx, hy + dy, e_ridge)

    rootlets: list[tuple[int, int, Sequence[tuple[int, int]]]] = [
        (4, 6, [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (5, 1), (6, 0)]),
        (31, 9, [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (5, 2), (6, 3), (3, 3), (4, 4)]),
        (50, 25, [(0, 0), (1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2), (7, 2), (8, 3)]),
        (14, 28, [(0, 1), (1, 1), (2, 0), (3, 0), (4, 1), (5, 1), (6, 2), (4, 2), (5, 3)]),
        (36, 42, [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2), (6, 1), (7, 1)]),
        (58, 56, [(0, 0), (1, 1), (2, 1), (3, 1), (4, 2), (5, 2), (6, 3), (7, 3)]),
        (21, 49, [(0, 0), (1, 0), (2, 1), (3, 2), (4, 2), (5, 3)]),
    ]
    for rx0, ry0, seg in rootlets:
        for dx, dy in seg:
            tc.set_wrap(rx0 + dx, ry0 + dy + 1, e_peat)
            tc.set_wrap(rx0 + dx - 1, ry0 + dy, e_humus)
        for idx, (dx, dy) in enumerate(seg):
            tc.set_wrap(rx0 + dx, ry0 + dy, r_fiber if idx % 3 != 2 else e_ridge)
        lx, ly = seg[-1]
        tc.set_wrap(rx0 + lx + 1, ry0 + ly, e_ridge)

    pebbles: list[tuple[int, int, int]] = [
        (7, 15, 0), (19, 6, 1), (27, 19, 0), (46, 8, 2), (59, 14, 1),
        (3, 33, 2), (22, 24, 1), (39, 29, 0), (48, 36, 1), (61, 31, 0),
        (9, 46, 1), (28, 45, 2), (44, 51, 0), (53, 61, 1), (17, 60, 0),
        (33, 14, 2), (12, 39, 0), (56, 20, 2),
    ]
    for px0, py0, kind in pebbles:
        if kind == 0:
            tc.stamp_wrap(
                px0, py0,
                [(-1, 0, e_ridge), (0, 0, p_stone), (1, 0, p_grey), (2, 0, e_ridge),
                 (0, 1, p_grey), (1, 1, p_shale), (2, 1, e_clay)],
            )
        elif kind == 1:
            tc.stamp_wrap(px0, py0, [(0, 0, p_grey), (1, 0, e_ridge), (0, 1, p_shale), (1, 1, e_peat)])
        else:
            tc.stamp_wrap(
                px0, py0,
                [(0, 0, e_lit), (1, 0, e_lit), (2, 0, e_ridge),
                 (0, 1, e_ridge), (1, 1, e_peat), (2, 1, e_clay)],
            )

    tc.cushion_oklab_jumps(
        [e_hollow, e_clay, p_shale, e_peat, e_cool, e_base, e_humus, e_ridge, p_grey, r_fiber, e_lit, p_stone],
        max_dl_jump=9.8,
        passes=1,
    )
    return tc.im


# ==============================================================================
# SPRITE 3: gm-w12-ter-dead-lawn.png (64x64, terrain)
# Withered aristocratic manor lawn (muted olive-brown turf & dry grass tufts)
# ==============================================================================

def build_ter_dead_lawn(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """64x64 toroidal withered aristocratic manor lawn (`moss`/`soil`/`foliage`)."""
    m_deep = ramps["moss"][1]       # #3a4526 L=37.2 deep damp olive-moss pocket
    f_deep = ramps["foliage"][2]    # #204c2c L=37.6 dark overgrown yew-grass recess
    s_soil = ramps["soil"][2]       # #604034 L=40.5 bare damp manor soil scuff
    t_thatch = ramps["straw"][1]    # #5f5230 L=44.3 withered olive-brown dead thatch
    f_mid = ramps["foliage"][3]     # #2f6a36 L=47.1 surviving muted turf green blade
    m_turf = ramps["moss"][2]       # #566432 L=47.9 primary muted olive manor turf
    t_sage = ramps["flagstone"][2]  # #605f52 L=48.2 frosted grey-sage dead sedge
    f_dew = ramps["midori"][3]      # #3d6a5a L=48.7 cool night-dew clover cluster
    s_dry = ramps["soil"][3]        # #7e5c44 L=50.4 dry autumn-brown grass stolon
    f_tip = ramps["lawn"][2]        # #3d7b39 L=52.5 upper muted olive-green blade tip

    tc = ToroidalTerrainCanvas(64, 64, ramps, m_turf)
    turf_bed = toroidal_brush_field(64, 64, seed=3441, rx=4, ry=2)
    thatch_weave = toroidal_brush_field(64, 64, seed=3449, rx=3, ry=1)
    patch_field = toroidal_brush_field(64, 64, seed=3457, rx=5, ry=3)

    for y in range(64):
        for x in range(64):
            tb = turf_bed[y][x]
            tw = thatch_weave[y][x]
            pf = patch_field[y][x]
            if pf < -0.22:
                col = s_soil if tw < -0.14 else (t_thatch if tw < 0.16 else s_dry)
            elif pf > 0.20:
                if tb < -0.18:
                    col = f_deep if tw < 0.0 else m_deep
                elif tb < 0.14:
                    col = f_mid if tw < 0.06 else f_dew
                else:
                    col = f_tip if tw > 0.18 else m_turf
            else:
                v = 0.55 * tb + 0.45 * tw
                if v < -0.22:
                    col = m_deep
                elif v < -0.06:
                    col = t_thatch
                elif v < 0.14:
                    col = m_turf if pf >= -0.04 else t_sage
                elif v < 0.26:
                    col = s_dry if pf < 0.0 else f_mid
                else:
                    col = s_dry
            tc.pix[x, y] = col

    tuft_templates: list[list[tuple[int, int, RGBA]]] = [
        [(-1, 1, t_thatch), (0, 1, m_deep), (1, 1, t_thatch), (2, 1, s_soil),
         (-1, 0, s_dry), (0, 0, m_turf), (1, 0, s_dry), (2, 0, t_sage), (1, -1, s_dry)],
        [(-1, 1, m_deep), (0, 1, f_deep), (1, 1, m_deep),
         (-2, 0, m_turf), (-1, 0, f_mid), (0, 0, m_turf), (1, 0, f_mid), (-1, -1, f_tip), (1, -1, m_turf)],
        [(0, 1, s_soil), (1, 1, t_thatch), (2, 1, s_soil),
         (-1, 0, t_thatch), (0, 0, s_dry), (1, 0, s_dry), (2, 0, t_sage), (3, 0, t_thatch)],
        [(0, 1, m_deep), (1, 1, f_deep),
         (-1, 0, m_turf), (0, 0, f_dew), (1, 0, f_dew), (2, 0, m_turf), (0, -1, m_turf), (1, -1, f_tip)],
        [(-1, 1, s_soil), (0, 1, s_soil), (1, 1, t_thatch),
         (-1, 0, t_thatch), (0, 0, s_dry), (1, 0, t_sage), (2, 0, s_dry)],
        [(0, 1, m_deep), (1, 1, t_thatch), (2, 1, m_deep),
         (0, 0, m_turf), (1, 0, t_sage), (2, 0, m_turf), (1, -1, s_dry), (2, -1, t_sage)],
    ]

    for gy in range(8):
        for gx in range(8):
            hv = h32(gx, gy, 773)
            cx = (gx * 8 + (hv % 6) + ((gy % 2) * 3)) % 64
            cy = (gy * 8 + ((hv >> 4) % 6)) % 64
            tc.stamp_wrap(cx, cy, tuft_templates[(hv >> 9) % len(tuft_templates)])

    tc.cushion_oklab_jumps(
        [m_deep, f_deep, s_soil, t_thatch, f_mid, m_turf, t_sage, f_dew, s_dry, f_tip],
        max_dl_jump=9.4,
        passes=1,
    )
    return tc.im


# ==============================================================================
# SPRITE 4: gm-w12-ter-manor-parquet.png (64x64, terrain)
# Aged dark walnut herringbone / V-chevron manor hall flooring
# ==============================================================================

def build_ter_manor_parquet(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """64x64 toroidal aged dark walnut V-chevron herringbone parquet flooring."""
    w_seam = ramps["wood"][2]        # #4a2e2c L=33.5 recessed V-chevron seam
    w_mahog = ramps["floorwood"][1]  # #5c3020 L=36.2 aged mahogany-walnut shadow slat
    w_smoke = ramps["darkwood"][4]   # #5c3a30 L=38.6 deep smoked walnut slat body
    w_rose = ramps["cedar"][1]       # #5a3b38 L=38.7 cool aged rosewood undertone
    w_body = ramps["wood"][3]        # #633f2e L=40.5 primary warm aged walnut body
    w_amber = ramps["floorwood"][2]  # #804818 L=46.0 warm amber heartwood streak
    w_satin = ramps["darkwood"][5]   # #744e3c L=46.1 satin medium walnut lit slat
    w_wax = ramps["cedar"][2]        # #7a543e L=48.1 waxed walnut upper woodgrain
    w_glint = ramps["wood"][4]       # #7e5536 L=48.7 crisp top-bevel wax glint

    tc = ToroidalTerrainCanvas(64, 64, ramps, w_body)
    grain_field = toroidal_brush_field(64, 64, seed=3463, rx=2, ry=2)

    for y in range(64):
        for x in range(64):
            rx = (x - 5) % 64
            col_idx = rx // 16
            cx = rx % 16
            rising_wing = (col_idx % 2) == 0
            u = (y + cx) % 64 if rising_wing else (y + (15 - cx)) % 64

            strip_id = u // 8
            su = u % 8
            slat_hash = h32(col_idx, strip_id, 557)
            slat_var = slat_hash % 4
            gv = grain_field[y][x]
            fiber = (cx * 3 + (slat_hash & 7)) % 7

            if cx == 0:
                if su == 0:
                    col = w_seam
                elif rising_wing:
                    col = w_seam if (y % 2 == 0) else w_mahog
                else:
                    col = w_mahog if su < 6 else w_smoke
            elif cx == 15:
                if su == 0:
                    col = w_seam
                elif rising_wing:
                    col = w_wax if (2 <= su <= 5 and slat_var != 1) else w_satin
                else:
                    col = w_smoke if su >= 2 else w_mahog
            elif su == 0:
                col = w_seam if (2 <= cx <= 13 or (cx + strip_id) % 2 == 0) else w_mahog
            elif su == 1:
                if rising_wing:
                    col = (w_glint if gv > -0.08 else w_wax) if (3 <= cx <= 12 and slat_var in (0, 2)) else w_satin
                else:
                    col = w_satin if (3 <= cx <= 12 and gv > -0.05) else w_body
            elif su == 7:
                col = (w_body if gv > -0.10 else w_smoke) if rising_wing else (w_mahog if gv < 0.08 else w_smoke)
            else:
                if rising_wing:
                    if slat_var == 0:
                        col = w_wax if (fiber in (1, 2) and gv > -0.06) else w_satin
                    elif slat_var == 1:
                        col = w_amber if (su in (3, 4) and 4 <= cx <= 11) else w_body
                    elif slat_var == 2:
                        col = w_satin if gv > -0.18 else w_body
                    else:
                        col = w_amber if (fiber == 3 and gv > 0.0) else (w_satin if su <= 3 else w_body)
                else:
                    if slat_var == 0:
                        col = w_body if (fiber in (2, 3) or gv > 0.08) else w_smoke
                    elif slat_var == 1:
                        col = w_satin if (su in (2, 3) and gv > 0.14) else w_rose
                    elif slat_var == 2:
                        col = w_mahog if (su >= 5 and gv < -0.06) else w_smoke
                    else:
                        col = w_body if gv > -0.06 else w_rose

                if (slat_hash & 15) == 3 and su == 4 and cx == 8:
                    col = w_mahog if rising_wing else w_seam

            tc.pix[x, y] = col

    tc.cushion_oklab_jumps(
        [w_seam, w_mahog, w_smoke, w_rose, w_body, w_amber, w_satin, w_wax, w_glint],
        max_dl_jump=9.6,
        passes=1,
    )
    return tc.im


# ==============================================================================
# Shared Architectural Helpers for 3/4 Gothic Masonry & Wrought Ironwork
# ==============================================================================

def draw_beveled_stone_cap_34(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y_top: int,
    top_rows: int,
    front_rows: int,
    *,
    joint_xs: Sequence[int] = (),
    moss_xs: Sequence[int] = (),
) -> None:
    """Sculpt an unmistakable 3/4 horizontal stone cap/coping slab + front cornice + drip shadow."""
    cv.hline(x0 + 1, x1 - 1, y_top, "slate", 1)
    cv.px(x0 + 1, y_top, "slate", 0)
    cv.px(x1 - 1, y_top, "slate", 0)

    for r in range(1, top_rows):
        yy = y_top + r
        lx = x0 + 1 if r == 1 else x0
        rx = x1 - 1 if r == 1 else x1
        cv.px(lx, yy, "slate", 0)
        cv.px(rx, yy, "slate", 0)
        for x in range(lx + 1, rx):
            if r == top_rows - 1:
                cv.px(x, yy, "stone", 6 if x < (lx + rx) // 2 else 5)
            elif r == 1:
                cv.px(x, yy, "stone", 5 if (x + r) % 5 != 0 else 4)
            else:
                cv.px(x, yy, "stone", 4 if (x * 3 + r) % 4 != 0 else 5)
        for jx in joint_xs:
            if lx < jx < rx:
                cv.px(jx, yy, "stone", 2 if r < top_rows - 1 else 3)

    for mx in moss_xs:
        if x0 + 1 < mx < x1 - 1 and top_rows >= 4:
            cv.px(mx, y_top + 2, "moss", 2)
            cv.px(mx + 1, y_top + 2, "moss", 3)

    y_front0 = y_top + top_rows
    for fr in range(front_rows):
        yy = y_front0 + fr
        cv.px(x0, yy, "slate", 0)
        cv.px(x1, yy, "slate", 0)
        for x in range(x0 + 1, x1):
            if fr == 0:
                cv.px(x, yy, "stone", 3 if x < (x0 + x1) // 2 + 2 else 2)
            else:
                cv.px(x, yy, "slate", 2 if (x % 3 != 0) else 1)
        for jx in joint_xs:
            if x0 < jx < x1:
                cv.px(jx, yy, "slate", 1)

    cv.hline(x0 + 1, x1 - 1, y_front0 + front_rows, "slate", 0)


def draw_fleur_finial(cv: PixelCanvas, cx: int, y_tip: int, *, grand: bool = True) -> None:
    """Draw a gilded brass fleur-de-lis spearhead finial centered on `cx`..`cx+1`."""
    if grand:
        cv.px(cx, y_tip, "brass", 5)
        cv.px(cx + 1, y_tip, "brass", 3)
        cv.px(cx, y_tip + 1, "brass", 4)
        cv.px(cx + 1, y_tip + 1, "brass", 2)
        cv.px(cx - 1, y_tip + 2, "brass", 4)
        cv.px(cx, y_tip + 2, "brass", 5)
        cv.px(cx + 1, y_tip + 2, "brass", 3)
        cv.px(cx + 2, y_tip + 2, "brass", 1)
        cv.px(cx - 1, y_tip + 3, "brass", 1)
        cv.px(cx, y_tip + 3, "brass", 3)
        cv.px(cx + 1, y_tip + 3, "brass", 2)
        cv.px(cx + 2, y_tip + 3, "brass", 0)
        cv.px(cx, y_tip + 4, "orange", 2)
        cv.px(cx + 1, y_tip + 4, "brass", 0)
    else:
        cv.px(cx, y_tip, "brass", 4)
        cv.px(cx + 1, y_tip, "brass", 2)
        cv.px(cx, y_tip + 1, "brass", 3)
        cv.px(cx + 1, y_tip + 1, "brass", 1)
        cv.px(cx, y_tip + 2, "brass", 1)
        cv.px(cx + 1, y_tip + 2, "brass", 0)


def draw_iron_bar_2px(
    cv: PixelCanvas,
    x_left: int,
    y0: int,
    y1: int,
    *,
    gleam_top: int | None = None,
) -> None:
    """Draw a 2px vertical wrought-iron picket with cool steel edge glint and kuro[0] contour."""
    for y in range(y0, y1 + 1):
        if gleam_top is not None and y <= gleam_top:
            cv.px(x_left, y, "steel", 4)
        elif y % 5 == 0:
            cv.px(x_left, y, "steel", 3)
        else:
            cv.px(x_left, y, "kuro", 3)
        cv.px(x_left + 1, y, "kuro", 0 if y % 4 != 0 else 1)


# ==============================================================================
# SPRITE 5: gm-w12-wrought-iron-gate.png (6x4 = 96x64px, structure)
# Twin grand rusticated dark ashlar piers + winged gargoyles + amber lanterns +
# sweeping double Gothic arched wrought-iron gate
# ==============================================================================

GARGOYLE_ROWS_FACING_RIGHT: tuple[str, ...] = (
    ".hH......h....h...h..",  # y=1 : outer wing-claw, twin horns (9,14), inner wing-claw (18)
    "cHHc.....Hc..cH..hWSc",  # y=2 : arched bat-wing crest + horn shafts + inner wing tip
    "cLWHc...cHLLWWc.hWWSc",  # y=3 : sunlit wing ridge + sculpted skull + inner wing
    "cSLWHc..cHLLLLWchWWSc",  # y=4 : upper wing membrane + heavy stone brow ridge
    "cSSLWWccSWcWWcWScWWc.",  # y=5 : wing-root + deep-set eye brow sockets
    ".cSmLWWcWcEWsEcWScSc.",  # y=6 : two distinct ember eyes (col 10 & 13) + snout bridge
    ".ccSmmWcSWLLLLSWcc...",  # y=7 : scalloped bat wing + flared snarling stone muzzle
    "..c.cSmcSWhccWhScc...",  # y=8 : wing scallop + bared stone fangs (`h..h`)
    ".....ccSSWWWWWWSSc...",  # y=9 : lower jaw & broad gargoyle neck/chest
    "......cSHLLLLWWScc...",  # y=10: sunlit muscular stone shoulders & chest
    ".....cSHLLssLLWWSSc..",  # y=11: carved ribcage & folded stone forearms
    "...ccSWLssWWssLWWSc..",  # y=12: coiled tail tip (left) + hunched haunches
    "..cHSWLssWmmWssWWSc..",  # y=13: tail curve + mossy chest recess + haunch
    "..cSSmWWsWccWsWWSSc..",  # y=14: separated fore-limbs & crouched knees
    "...ccSSWWc..cWWSSc...",  # y=15: twin stone shins descending to plinth
    ".....chHc....chHc....",  # y=16: twin stone talons gripping pedestal edge
    "....cHHHHWWWWLLLLSc..",  # y=17: 3/4 sunlit statue pedestal top slab
    "....cSSSSSSSSSSSSScc.",  # y=18: pedestal base seated on pier cap top plane
)

GARGOYLE_LEGEND: dict[str, tuple[str, int] | None] = {
    "c": ("slate", 0),   # #1c1a2c soft dark slate contour (ZERO #000000)
    "S": ("slate", 2),   # #403a56 deep carved stone shadow
    "s": ("slate", 3),   # #5a546c mid slate muscle/rib shadow
    "W": ("stone", 3),   # #928484 weathered gargoyle limestone midtone
    "L": ("stone", 4),   # #aa9a94 sunlit stone shoulder/brow
    "H": ("stone", 5),   # #c4b8ac bright top-left moonlight stone highlight
    "h": ("stone", 6),   # #dcd4c4 sharp horn/claw/fang specular tip
    "m": ("moss", 2),    # #566432 damp olive moss in wing/flank crevices
    "E": ("orange", 4),  # #e8a448 eerie ember-amber gargoyle eye glint
}


def _draw_gate_pier(cv: PixelCanvas, x_shaft0: int, x_shaft1: int, *, is_left: bool) -> None:
    """Draw one grand rusticated dark ashlar Gothic gate pier (`21px` shaft, `23px` cap/base)."""
    cap_x0 = x_shaft0 - 1
    cap_x1 = x_shaft1 + 1
    draw_beveled_stone_cap_34(
        cv,
        cap_x0,
        cap_x1,
        y_top=19,
        top_rows=6,
        front_rows=3,
        joint_xs=(x_shaft0 + 6, x_shaft0 + 14),
        moss_xs=(x_shaft0 + 3, x_shaft0 + 16) if is_left else (x_shaft0 + 4, x_shaft0 + 15),
    )

    cv.vline(x_shaft0, 28, 54, "slate", 0)
    cv.vline(x_shaft1, 28, 54, "slate", 0)

    for y in range(28, 55):
        course = (y - 28) // 5
        cy = (y - 28) % 5
        long_quoin = (course % 2) == 0
        q_left_end = x_shaft0 + (5 if long_quoin else 4)
        q_right_start = x_shaft1 - (4 if long_quoin else 5)

        for x in range(x_shaft0 + 1, x_shaft1):
            if y == 28:
                cv.px(x, y, "slate", 0 if x % 2 == 0 else 1)
                continue
            if cy == 4:
                cv.px(x, y, "slate", 1)
            elif x <= q_left_end:
                if x == q_left_end:
                    cv.px(x, y, "slate", 1)
                elif cy == 0:
                    cv.px(x, y, "slate", 4 if x < q_left_end - 1 else 3)
                else:
                    cv.px(x, y, "slate", 3 if x <= x_shaft0 + 2 else 2)
            elif x >= q_right_start:
                if x == q_right_start:
                    cv.px(x, y, "slate", 1)
                elif cy == 0:
                    cv.px(x, y, "slate", 3)
                else:
                    cv.px(x, y, "slate", 2 if x < x_shaft1 - 1 else 1)
            else:
                cv.px(x, y, "slate", 2)

    # Recessed Gothic pointed-arch blind tracery niche (`x_shaft0+5 .. x_shaft1-5`, `y = 32..51`)
    ncx = (x_shaft0 + x_shaft1) // 2
    for y in range(32, 52):
        dy = y - 32
        half_w = (dy + 1) if dy < 4 else 5
        ax0 = ncx - half_w
        ax1 = ncx + half_w
        for x in range(ax0, ax1 + 1):
            if x == ax0 or y == 32:
                cv.px(x, y, "slate", 0)
            elif x == ax1 or y == 51:
                cv.px(x, y, "slate", 3 if y == 51 else 4)
            elif x == ncx and 35 <= y <= 49:
                cv.px(x, y, "stone", 3)
            elif y == 40 and (ncx - 3) <= x <= (ncx + 3):
                cv.px(x, y, "stone", 3)
            elif y == 35 and abs(x - ncx) == 2:
                cv.px(x, y, "stone", 2)
            else:
                cv.px(x, y, "slate", 1)

    # Warm golden lantern bounce light on inner pier quoins (`y = 31..42`)
    inner_cols = (x_shaft1 - 1, x_shaft1 - 2, x_shaft1 - 3) if is_left else (x_shaft0 + 1, x_shaft0 + 2, x_shaft0 + 3)
    for y in range(31, 43):
        if (y - 28) % 5 == 4:
            continue
        dist_y = abs(y - 36)
        if dist_y <= 2:
            cv.px(inner_cols[0], y, "straw", 3)
            cv.px(inner_cols[1], y, "stone", 4)
            cv.px(inner_cols[2], y, "stone", 3)
        elif dist_y <= 4:
            cv.px(inner_cols[0], y, "stone", 4)
            cv.px(inner_cols[1], y, "stone", 3)
        else:
            cv.px(inner_cols[0], y, "stone", 3)

    moss_spots = (
        [(x_shaft0 + 2, 50), (x_shaft0 + 3, 50), (x_shaft0 + 2, 51), (x_shaft1 - 3, 52), (x_shaft1 - 2, 53)]
        if is_left
        else [(x_shaft0 + 2, 52), (x_shaft0 + 3, 53), (x_shaft1 - 3, 50), (x_shaft1 - 2, 50), (x_shaft1 - 2, 51)]
    )
    for mx, my in moss_spots:
        cv.px(mx, my, "moss", 2 if (mx + my) % 2 == 0 else 1)

    # Stepped 3/4 stone plinth base (`y = 55..63`)
    cv.hline(cap_x0, cap_x1, 55, "slate", 0)
    for x in range(cap_x0 + 1, cap_x1):
        cv.px(x, 55, "stone", 4 if x % 4 != 0 else 3)
        cv.px(x, 56, "stone", 4)
        cv.px(x, 57, "stone", 5 if x < (cap_x0 + cap_x1) // 2 else 4)
    for ry in (56, 57):
        cv.px(cap_x0, ry, "slate", 0)
        cv.px(cap_x1, ry, "slate", 0)

    for y in range(58, 62):
        cv.px(cap_x0, y, "slate", 0)
        cv.px(cap_x1, y, "slate", 0)
        for x in range(cap_x0 + 1, cap_x1):
            if x in (cap_x0 + 7, cap_x0 + 15):
                cv.px(x, y, "slate", 1)
            elif y == 58:
                cv.px(x, y, "stone", 2 if x < (cap_x0 + cap_x1) // 2 else 1)
            elif y == 61:
                cv.px(x, y, "slate", 1)
            else:
                cv.px(x, y, "slate", 2)

    for dx, dy, mi in ((2, 59, 2), (3, 60, 3), (4, 60, 2), (17, 60, 1), (18, 59, 2), (19, 60, 2)):
        cv.px(cap_x0 + dx, dy, "moss", mi)

    cv.hline(cap_x0, cap_x1, 62, "kuro", 0)
    cv.hline(cap_x0 + 1, cap_x1 - 1, 63, "slate", 0)


def _draw_victorian_lantern(cv: PixelCanvas, anchor_x: int, *, project_right: bool) -> None:
    """Draw a warm amber Victorian wrought-iron & brass carriage lantern on an iron scroll bracket."""
    d = 1 if project_right else -1
    cx = anchor_x + 4 * d

    cv.vline(anchor_x, 29, 35, "kuro", 0)
    for step in range(1, 5):
        cv.px(anchor_x + step * d, 30, "kuro", 1)
        cv.px(anchor_x + step * d, 31, "steel", 3 if step in (2, 3) else 1)
    cv.px(anchor_x + 1 * d, 29, "kuro", 1)
    cv.px(anchor_x + 2 * d, 28, "brass", 2)
    cv.px(anchor_x + 1 * d, 33, "kuro", 1)
    cv.px(anchor_x + 2 * d, 32, "kuro", 2)

    cv.px(cx, 31, "brass", 4)
    cv.hline(cx - 1, cx + 1, 32, "brass", 3)
    cv.px(cx + 1, 32, "brass", 1)
    cv.hline(cx - 2, cx + 2, 33, "kuro", 0)
    cv.px(cx - 1, 33, "brass", 3)
    cv.px(cx, 33, "brass", 2)

    for y in range(34, 40):
        cv.px(cx - 2, y, "kuro", 0)
        cv.px(cx + 2, y, "kuro", 0)
        if y == 34:
            cv.px(cx - 1, y, "orange", 4)
            cv.px(cx, y, "brass", 5)
            cv.px(cx + 1, y, "orange", 3)
        elif y in (35, 36):
            cv.px(cx - 1, y, "brass", 4)
            cv.px(cx, y, "brass", 5)
            cv.px(cx + 1, y, "orange", 4)
        elif y in (37, 38):
            cv.px(cx - 1, y, "orange", 4)
            cv.px(cx, y, "brass", 4)
            cv.px(cx + 1, y, "orange", 3)
        else:
            cv.px(cx - 1, y, "orange", 3)
            cv.px(cx, y, "orange", 4)
            cv.px(cx + 1, y, "orange", 2)

    cv.hline(cx - 1, cx + 1, 40, "brass", 1)
    cv.px(cx - 1, 40, "brass", 3)
    cv.px(cx, 41, "kuro", 0)
    cv.px(cx, 42, "brass", 2)


def _arch_top_y(x: int) -> int:
    """Pointed Gothic arch curve for central double gate (`x = 24..71`, apex at `x = 47.5`)."""
    t = abs(x - 47.5) / 23.5
    return int(round(10.0 + 17.0 * (t ** 1.48)))


def build_str_wrought_iron_gate(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """96x64 (6x4 tiles) grand Gothic wrought-iron double arch gate & gargoyle piers."""
    cv = PixelCanvas(96, 64, ramps, wrap_x=False)

    # Side fence-connection iron lugs (`x = 0..1` and `x = 94..95`)
    for side_x0, side_x1 in ((0, 1), (94, 95)):
        cv.hline(side_x0, side_x1, 41, "steel", 3)
        cv.hline(side_x0, side_x1, 42, "kuro", 0)
        cv.hline(side_x0, side_x1, 49, "steel", 2)
        cv.hline(side_x0, side_x1, 50, "kuro", 0)

    # Recessed dark stone & iron threshold curb spanning between piers (`x = 23..72, y = 60..63`)
    cv.hline(23, 72, 60, "slate", 3)
    cv.hline(23, 72, 61, "slate", 2)
    cv.hline(23, 72, 62, "kuro", 0)
    cv.hline(24, 71, 63, "slate", 0)
    for tx in (31, 39, 47, 48, 56, 64):
        cv.px(tx, 60, "slate", 1)
        cv.px(tx, 61, "slate", 1)
    cv.px(47, 60, "brass", 2)
    cv.px(48, 60, "brass", 1)

    # Horizontal transom, mid-lock & shoe rails (`y = 28..29`, `y = 42..43`, `y = 57..58`)
    for ry, hi_idx in ((28, 4), (42, 3), (57, 3)):
        cv.hline(23, 72, ry, "steel", hi_idx)
        cv.hline(23, 72, ry + 1, "kuro", 0)
        cv.px(47, ry, "kuro", 1)
        cv.px(48, ry, "steel", 3)

    # Forged iron hinge straps bolted into stone piers
    for hy in (27, 41, 55):
        cv.rect(23, hy, 25, hy + 2, "kuro", 1)
        cv.px(23, hy, "steel", 3)
        cv.px(24, hy + 1, "brass", 2)
        cv.rect(70, hy, 72, hy + 2, "kuro", 1)
        cv.px(71, hy, "steel", 3)
        cv.px(71, hy + 1, "brass", 2)

    # Open-work Gothic trefoil cusp frieze under transom rail (`y = 30..32`)
    for bx in (26, 31, 36, 41, 52, 57, 62, 67):
        cv.px(bx, 30, "kuro", 1)
        cv.px(bx + 2, 30, "kuro", 1)
        cv.px(bx + 1, 31, "steel", 2)
        cv.px(bx + 1, 32, "kuro", 0)

    # Outer hinge stiles & central double meeting stiles
    draw_iron_bar_2px(cv, 24, _arch_top_y(24), 59, gleam_top=32)
    draw_iron_bar_2px(cv, 70, _arch_top_y(70), 59, gleam_top=32)
    draw_iron_bar_2px(cv, 46, 10, 60, gleam_top=26)
    draw_iron_bar_2px(cv, 48, 10, 60, gleam_top=26)

    # Primary vertical pickets crowned above the Gothic arch with gilded fleur-de-lis finials
    for px_x in (28, 33, 38, 42, 52, 56, 61, 66):
        ay = _arch_top_y(px_x)
        finial_y = max(4, ay - 6)
        draw_iron_bar_2px(cv, px_x, finial_y + 4, 59, gleam_top=ay + 3)
        draw_fleur_finial(cv, px_x, finial_y, grand=True)

    # Shorter lower dog-bars (`y = 45..58`) with gilded lance tips
    for dx in (31, 36, 40, 44, 51, 55, 59, 64):
        cv.vline(dx, 47, 58, "kuro", 1)
        cv.px(dx, 45, "brass", 4)
        cv.px(dx, 46, "brass", 1)

    # Sweeping double Gothic arch bands + scrollwork volute rings
    for x in range(24, 72):
        yo = _arch_top_y(x)
        yi = min(27, yo + 5)
        cv.px(x, yo, "steel", 4 if x < 48 else 3)
        cv.px(x, yo + 1, "kuro", 0)
        if yi > yo + 2:
            cv.px(x, yi, "steel", 3)
            cv.px(x, yi + 1, "kuro", 0)
        if yi - yo >= 4 and x in (30, 35, 36, 40, 55, 59, 60, 65):
            ym = (yo + yi) // 2
            cv.px(x, ym, "brass" if x in (35, 60) else "kuro", 2)

    # Central Aristocratic Crest Medallion (`x = 43..52, y = 12..24`) & Gilded Spire Cross (`y = 1..11`)
    cv.px(47, 1, "brass", 5)
    cv.px(48, 1, "brass", 3)
    cv.px(47, 2, "brass", 4)
    cv.px(48, 2, "brass", 2)
    cv.hline(45, 50, 4, "brass", 3)
    cv.px(45, 4, "brass", 5)
    cv.px(50, 4, "brass", 1)
    cv.hline(46, 49, 5, "brass", 0)
    for sy in range(3, 12):
        if sy not in (4, 5):
            cv.px(47, sy, "brass", 4 if sy < 7 else 3)
            cv.px(48, sy, "brass", 1)
    for sx, sy in ((41, 12), (42, 11), (43, 10), (44, 11), (51, 11), (52, 10), (53, 11), (54, 12)):
        cv.px(sx, sy, "brass", 3 if sx < 48 else 2)

    for y in range(12, 25):
        inset = 0 if 14 <= y <= 20 else (1 if y in (13, 21, 22) else 2)
        lx = 43 + inset
        rx = 52 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (12, 24):
                cv.px(x, y, "kuro", 0)
            elif x in (lx + 1, rx - 1) or y in (13, 23):
                cv.px(x, y, "brass", 4 if (x + y) < 62 else 2)
            else:
                cv.px(x, y, "red", 2 if y < 18 else 1)

    cv.px(47, 15, "brass", 5)
    cv.px(48, 15, "brass", 3)
    cv.hline(46, 49, 17, "brass", 4)
    cv.px(49, 17, "brass", 2)
    for my, b_l, b_r in ((16, 4, 3), (18, 4, 2), (19, 3, 1)):
        cv.px(47, my, "brass", b_l)
        cv.px(48, my, "brass", b_r)

    # Riveted Iron Center Lockbox (`x = 44..51, y = 39..46`)
    cv.rect(44, 39, 51, 46, "kuro", 0)
    cv.rect(45, 40, 50, 45, "kuro", 2)
    cv.hline(45, 50, 40, "steel", 4)
    cv.vline(45, 40, 45, "steel", 3)
    for rx, ry in ((45, 40), (50, 40), (45, 45), (50, 45)):
        cv.px(rx, ry, "steel", 5 if rx == 45 else 3)
    cv.rect(47, 41, 48, 44, "brass", 2)
    cv.px(47, 41, "brass", 4)
    cv.px(47, 42, "kuro", 0)
    cv.px(47, 43, "kuro", 0)
    cv.px(49, 43, "brass", 4)

    # Twin Grand Rusticated Dark Ashlar Piers, Perched Gargoyles & Amber Lanterns
    _draw_gate_pier(cv, 2, 22, is_left=True)
    _draw_gate_pier(cv, 73, 93, is_left=False)
    cv.draw_ascii_map(2, 1, GARGOYLE_ROWS_FACING_RIGHT, GARGOYLE_LEGEND, flip_x=False)
    cv.draw_ascii_map(73, 1, GARGOYLE_ROWS_FACING_RIGHT, GARGOYLE_LEGEND, flip_x=True)
    _draw_victorian_lantern(cv, 22, project_right=True)
    _draw_victorian_lantern(cv, 73, project_right=False)

    return cv.im


# ==============================================================================
# SPRITE 6: gm-w12-stone-iron-fence-h.png (4x2 = 64x32px, structure)
# Horizontally seamless (`x=0` wraps cleanly to `x=63`!) Gothic perimeter fence
# ==============================================================================

def build_str_stone_iron_fence_h(ramps: dict[str, list[RGBA]]) -> Image.Image:
    """64x32 (4x2 tiles) horizontally x-mod-64 seamless Gothic stone & wrought-iron fence."""
    cv = PixelCanvas(64, 32, ramps, wrap_x=True)

    # 1. Mossy Ashlar Stone Plinth Wall + Unmistakable 3/4 Beveled Stone Coping (`y = 18..31`)
    #    5px horizontal top plane (`y = 18..22`) over 14px stone base = 35.7% top plane!
    for x in range(64):
        cv.px(x, 18, "slate", 1)
        cv.px(x, 19, "stone", 5 if ((x + 3) % 8 != 0) else 4)
        cv.px(x, 20, "stone", 4 if ((x + 2) % 8 != 0) else 5)
        cv.px(x, 21, "stone", 4)
        cv.px(x, 22, "stone", 6 if (((x + 4) % 16) < 11) else 5)
        cv.px(x, 23, "stone", 3 if (((x + 3) % 8) != 7) else 2)
        cv.px(x, 24, "slate", 0)

    for jx in (8, 20, 44, 56):
        for jy in range(19, 24):
            cv.px(jx, jy, "stone", 2 if jy < 22 else 3)
        cv.px(jx, 23, "slate", 1)

    for mx in (3, 15, 47, 59):
        cv.px(mx, 20, "moss", 2)
        cv.px(mx + 1, 20, "moss", 3)

    joints_a = {6, 22, 38, 54}
    joints_b = {14, 30, 46, 62}
    for y in range(25, 31):
        jset = joints_a if y <= 27 else joints_b
        for x in range(64):
            if y == 27 and x not in joints_a:
                cv.px(x, y, "slate", 1)
            elif x in jset:
                cv.px(x, y, "slate", 1 if y != 30 else 0)
            elif ((x - 1) % 64) in jset and y in (25, 28):
                cv.px(x, y, "stone", 3)
            elif ((x + 1) % 64) in jset:
                cv.px(x, y, "slate", 2)
            else:
                cv.px(x, y, "slate", 3 if (y in (25, 28) and (x // 4) % 2 == 0) else 2)

    moss_patches: list[tuple[int, int, int]] = [
        (0, 29, 2), (1, 29, 3), (1, 30, 2), (2, 30, 1),
        (11, 28, 2), (12, 29, 3), (13, 29, 2), (12, 30, 1),
        (18, 30, 2), (19, 29, 2), (19, 30, 1),
        (42, 29, 2), (43, 28, 3), (43, 29, 2), (44, 30, 1),
        (51, 30, 2), (52, 29, 3), (52, 30, 2), (53, 30, 1),
        (62, 30, 1), (63, 29, 2), (63, 30, 2),
    ]
    for mx, my, mi in moss_patches:
        cv.px(mx, my, "moss", mi)

    for x in range(64):
        cv.px(x, 31, "kuro", 0)

    # 2. Horizontally Seamless Wrought-Iron Rails, Gothic Trefoil Mid-Rail & Gilded Spears
    for x in range(64):
        cv.px(x, 8, "steel", 4 if (x % 4 != 3) else 3)
        cv.px(x, 9, "kuro", 0)
        cv.px(x, 13, "steel", 3)
        cv.px(x, 14, "kuro", 0)
        cv.px(x, 17, "kuro", 1 if x % 2 == 0 else 0)

    for bx in (3, 7, 11, 15, 19, 23, 39, 43, 47, 51, 55, 59, 63):
        cv.px(bx, 10, "kuro", 1)
        cv.px(bx + 1, 10, "steel", 2)
        cv.px(bx, 12, "steel", 2)
        cv.px(bx + 1, 12, "kuro", 1)
        if bx in (7, 15, 43, 51, 59):
            cv.px(bx, 11, "brass", 2)
            cv.px(bx + 1, 11, "kuro", 0)

    picket_xs = (1, 5, 9, 13, 17, 21, 41, 45, 49, 53, 57, 61)
    tall_set = {1, 9, 17, 45, 53, 61}
    for px_x in picket_xs:
        is_tall = px_x in tall_set
        y_tip = 2 if is_tall else 5
        bar_top = y_tip + (4 if is_tall else 3)
        draw_iron_bar_2px(cv, px_x, bar_top, 19, gleam_top=12)
        draw_fleur_finial(cv, px_x, y_tip, grand=is_tall)
        cv.px(px_x, 20, "slate", 1)
        cv.px(px_x + 1, 20, "slate", 0)

    # 3. Projecting Periodic Stone Post Pilaster (`x = 25..38`, cap `x = 24..39`, `y = 1..31`)
    cv.hline(31, 32, 1, "stone", 6)
    cv.px(30, 2, "slate", 0)
    cv.px(31, 2, "stone", 5)
    cv.px(32, 2, "stone", 4)
    cv.px(33, 2, "slate", 0)

    cv.px(29, 3, "slate", 0)
    cv.px(30, 3, "stone", 5)
    cv.px(31, 3, "stone", 4)
    cv.px(32, 3, "stone", 3)
    cv.px(33, 3, "slate", 2)
    cv.px(34, 3, "slate", 0)

    cv.hline(29, 34, 4, "slate", 0)
    cv.px(30, 4, "stone", 4)
    cv.px(31, 4, "stone", 3)
    cv.px(32, 4, "slate", 2)
    cv.px(33, 4, "slate", 1)
    cv.hline(28, 35, 5, "stone", 4)
    cv.px(28, 5, "slate", 0)
    cv.px(35, 5, "slate", 0)

    draw_beveled_stone_cap_34(cv, 24, 39, y_top=6, top_rows=5, front_rows=2, moss_xs=(27,))

    cv.vline(25, 13, 30, "slate", 0)
    cv.vline(38, 13, 30, "slate", 0)
    for sy in range(19, 31):
        cv.px(39, sy, "slate", 0 if sy in (23, 24, 30) else 1)

    for y in range(13, 31):
        cy = (y - 13) % 4
        long_q = (((y - 13) // 4) % 2) == 0
        ql = 25 + (3 if long_q else 2)
        qr = 38 - (2 if long_q else 3)
        for x in range(26, 38):
            if y == 13:
                cv.px(x, y, "slate", 0 if x % 2 == 0 else 1)
            elif cy == 3 and y < 29:
                cv.px(x, y, "slate", 1)
            elif x <= ql:
                cv.px(x, y, "stone" if cy == 0 else "slate", 3 if x < ql else 1)
            elif x >= qr:
                cv.px(x, y, "slate", 1 if x == qr else 2)
            else:
                cv.px(x, y, "slate", 2)

    for y in range(15, 27):
        lx, rx = (31, 32) if y == 15 else ((30, 33) if y == 16 else (29, 34))
        for x in range(lx, rx + 1):
            if x == lx or y == 15:
                cv.px(x, y, "slate", 0)
            elif x == rx or y == 26:
                cv.px(x, y, "stone", 3)
            elif x in (31, 32) and 18 <= y <= 24:
                cv.px(x, y, "stone", 2 if x == 31 else 1)
            else:
                cv.px(x, y, "slate", 1)

    for ry in (8, 13, 17):
        cv.px(24, ry, "kuro", 1)
        cv.px(24, ry + 1 if ry < 17 else ry, "kuro", 0)
        cv.px(39, ry, "kuro", 1)
        cv.px(39, ry + 1 if ry < 17 else ry, "kuro", 0)

    cv.hline(24, 39, 28, "stone", 4)
    cv.px(24, 28, "slate", 0)
    cv.px(39, 28, "slate", 0)
    for y in (29, 30):
        cv.px(24, y, "slate", 0)
        cv.px(39, y, "slate", 0)
        for x in range(25, 39):
            cv.px(x, y, "slate", 2 if y == 29 else 1)
    cv.px(26, 29, "moss", 2)
    cv.px(27, 30, "moss", 3)
    cv.px(36, 30, "moss", 2)
    cv.hline(24, 39, 31, "kuro", 0)

    return cv.im


# ==============================================================================
# Standalone Batch Generation & Verification Entry Point
# ==============================================================================

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate G34 Gothic Manor terrains, gate & iron fence")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    parser.add_argument("--stage-ter", type=Path, default=DEFAULT_STAGE_TER_DIR)
    parser.add_argument("--stage-str", type=Path, default=DEFAULT_STAGE_STR_DIR)
    args = parser.parse_args(argv)

    ramps, allowed_rgb = load_fable_ramps(args.palette)
    args.stage_ter.mkdir(parents=True, exist_ok=True)
    args.stage_str.mkdir(parents=True, exist_ok=True)

    terrains: list[tuple[str, Image.Image]] = [
        ("gm-w12-ter-cobble-dark.png", build_ter_cobble_dark(ramps)),
        ("gm-w12-ter-graveyard-soil.png", build_ter_graveyard_soil(ramps)),
        ("gm-w12-ter-dead-lawn.png", build_ter_dead_lawn(ramps)),
        ("gm-w12-ter-manor-parquet.png", build_ter_manor_parquet(ramps)),
    ]
    structures: list[tuple[str, Image.Image, bool]] = [
        ("gm-w12-wrought-iron-gate.png", build_str_wrought_iron_gate(ramps), False),
        ("gm-w12-stone-iron-fence-h.png", build_str_stone_iron_fence_h(ramps), True),
    ]

    print("=== G34 Gothic Manor Terrains (64x64, mod-64 seamless) ===")
    for fname, im in terrains:
        rep = audit_image(fname, im, allowed_rgb, is_terrain=True, check_x_wrap=True)
        out_path = args.stage_ter / fname
        im.save(out_path, format="PNG")
        print(
            f"[TER] {fname:32s} {rep.width:2d}x{rep.height:<2d} "
            f"colors={rep.unique_colors:2d} dL={rep.dl_span:4.1f} adj={rep.adj_dl:4.2f} "
            f"seamX={rep.seam_x_dl:4.2f} seamY={rep.seam_y_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )

    print("=== G34 Gothic Manor Structures ===")
    for fname, im, x_wrap in structures:
        rep = audit_image(fname, im, allowed_rgb, is_terrain=False, check_x_wrap=x_wrap)
        out_path = args.stage_str / fname
        im.save(out_path, format="PNG")
        print(
            f"[STR] {fname:32s} {rep.width:2d}x{rep.height:<2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"seamX={rep.seam_x_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
