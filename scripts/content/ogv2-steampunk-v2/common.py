#!/usr/bin/env python3
"""Shared deterministic pixel-art helpers & strict verifier for Steampunk City v3 (Full-Spectrum Carbon)."""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
BUNDLE_DIR = ROOT / "tiledata" / "steampunk-ogv2-v2"
MODULAR_DIR = BUNDLE_DIR / "modular"
TERRAINS_DIR = BUNDLE_DIR / "terrains"
INDOOR_DIR = BUNDLE_DIR / "indoor"
PROPS_DIR = BUNDLE_DIR / "props"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def _srgb_lin(c: int) -> float:
    x = c / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def _rgb_oklab(rgb: RGB) -> tuple[float, float, float]:
    rl, gl, bl = _srgb_lin(rgb[0]), _srgb_lin(rgb[1]), _srgb_lin(rgb[2])
    l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)
INV_RAMP: dict[RGB, tuple[str, int]] = {}
for _rname, _cols in RAMPS.items():
    for _i, _rgba in enumerate(_cols):
        INV_RAMP.setdefault(_rgba[:3], (_rname, _i))


def R(ramp: str, idx: int) -> RGBA:
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


def darken_px(rgba: RGBA, steps: int = 1) -> RGBA:
    if rgba[3] == 0:
        return rgba
    hit = INV_RAMP.get(rgba[:3])
    if not hit:
        return rgba
    rname, idx = hit
    if idx >= steps:
        return R(rname, idx - steps)
    return R("kuro", 0 if steps >= 2 else 1)


def hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF)


def vnoise(x: float, y: float, seed: int = 31) -> float:
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    v00 = (hash2d(ix, iy, seed) & 0xFF) / 255.0
    v10 = (hash2d(ix + 1, iy, seed) & 0xFF) / 255.0
    v01 = (hash2d(ix, iy + 1, seed) & 0xFF) / 255.0
    v11 = (hash2d(ix + 1, iy + 1, seed) & 0xFF) / 255.0
    return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = R(ramp, idx)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 2) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = darken_px(self.px[x, y], steps)

    def radiosity(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color_mode: str = "gaslight",
        power: float = 1.0,
    ) -> None:
        smooth_radiosity_image(self.im, cx, cy, rx, ry, color_mode=color_mode, power=power)


_PALETTE_OKLAB_LIST: list[tuple[RGB, float, float, float]] = [
    (rgb, *_rgb_oklab(rgb)) for rgb in sorted(ALLOWED_RGB)
]
_NEAREST_CACHE: dict[tuple[int, int, int], RGBA] = {}


def nearest_palette_oklab(L: float, a: float, b: float) -> RGBA:
    key = (int(round(L * 400)), int(round(a * 400)), int(round(b * 400)))
    hit = _NEAREST_CACHE.get(key)
    if hit is not None:
        return hit
    best_d = 1e9
    best_rgb = (24, 22, 32)
    for rgb, pL, pa, pb in _PALETTE_OKLAB_LIST:
        d = (L - pL) ** 2 + (a - pa) ** 2 + (b - pb) ** 2
        if d < best_d:
            best_d = d
            best_rgb = rgb
    res: RGBA = (best_rgb[0], best_rgb[1], best_rgb[2], 255)
    _NEAREST_CACHE[key] = res
    return res


_LIGHT_OKLAB: dict[str, tuple[float, float, float]] = {
    "gaslight": _rgb_oklab((255, 206, 92)),
    "furnace":  _rgb_oklab((255, 118, 48)),
    "aether":   _rgb_oklab((72, 226, 255)),
    "emerald":  _rgb_oklab((68, 232, 152)),
    "voltaic":  _rgb_oklab((174, 112, 255)),
    "rose":     _rgb_oklab((255, 116, 152)),
    "cobalt":   _rgb_oklab((88, 146, 255)),
}

_WASHABLE_RAMPS = {
    "brick", "aka", "cha", "stone", "pavement", "ibushi", "kawara", "steel", "kuro",
    "wood", "darkwood", "cedar", "cream", "tarmac", "asphalt", "earth", "lane", "rooftile",
    "oxblood_brick", "terracotta_ornament", "honey_bathstone", "portland_ivory",
    "yorkstone_buff", "granite_blue", "porphyry_rose", "ochre_stucco", "sage_stucco",
    "lavender_ashlar", "prussian_iron", "british_racing_green", "burnished_copper",
    "verdigris_mint", "antique_bronze", "plum_slate", "pewter_zinc", "boiler_soot",
    "cotswold_limestone", "red_sandstone", "welsh_blue_slate", "soot_mortar",
    "cast_iron_olive", "gunmetal_blue", "tarnished_silver",
}


def smooth_radiosity_image(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_mode: str = "gaslight",
    power: float = 1.0,
) -> None:
    """Applies warm gaslight / furnace / aether / alchemical Oklab wall-wash radiosity in-place."""
    lL, la, lb = _LIGHT_OKLAB.get(color_mode, _LIGHT_OKLAB["gaslight"])
    px = im.load()
    if px is None:
        return
    w, h = im.size
    x0 = max(0, int(cx - rx - 1))
    x1 = min(w - 1, int(cx + rx + 1))
    y0 = max(0, int(cy - ry - 1))
    y1 = min(h - 1, int(cy + ry + 1))

    for y in range(y0, y1 + 1):
        dy = (y - cy) / max(1.0, ry)
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dist = math.sqrt(dx * dx + dy * dy)
            if dist >= 1.0:
                continue
            cur = px[x, y]
            if cur[3] == 0:
                continue
            hit = INV_RAMP.get(cur[:3])
            if hit and hit[0] not in _WASHABLE_RAMPS:
                continue
            cn = (vnoise((x // 2) * 0.55, (y // 2) * 0.55, 73) - 0.5) * 0.08
            t = max(0.0, min(0.62, ((1.0 - dist) ** 1.65) * 0.50 * power + cn))
            if t < 0.08:
                continue
            bL, ba, bb = _rgb_oklab(cur[:3])
            if bL < 0.16:
                continue
            mL = min(0.90, bL + (lL - bL) * (t * 0.68) + 0.04 * t)
            ma = ba + (la - ba) * (t ** 0.92)
            mb = bb + (lb - bb) * (t ** 0.92)
            px[x, y] = nearest_palette_oklab(mL, ma, mb)


def save_png(im: Image.Image, filename: str, out_dir: Path = MODULAR_DIR) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(out_dir))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Palette/alpha/black violation in {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return target
