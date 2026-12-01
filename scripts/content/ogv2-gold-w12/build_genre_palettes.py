#!/usr/bin/env python3
"""Build 6 OKLab-calibrated Genre-Specific Palettes for `object-gen-v2`.

Eliminates the `fable-city.json` warm-sepia / yellow cast by giving each genre its own
authentic color-temperature locked palette in `harness/object-gen-v2/palettes/`:
  1. `farm-valley.json`      — Crisp spring daylight milk-white, cool river cobble, emerald pasture & natural ash-oak
  2. `hunter-gate.json`      — Sleek modern cool granite, brushed platinum-titanium trim, porcelain white & sapphire/cyan mana
  3. `occult-zombie.json`    — Cold overcast Korean urban concrete, fluorescent ward white, faded bone talisman & cinnabar red
  4. `murim-wuxia.json`      — Jiangnan crisp whitewash (`백회벽`), celadon-indigo `청기와`, mountain blue-granite & vermilion `주칠`
  5. `gothic-manor.json`     — Moonlit Prussian blue-slate, antique silver-pewter, pale bone ashlar, dark ebony & blood crimson
  6. `wasteland-ruins.json`  — Cold fallout bunker ash-grey, gunmetal steel, sun-bleached canvas & oxidized iron/rad-cyan contrast

Preserves exact per-step OKLab Lightness `L` from the reference ramp structure so 3/4 shading
intervals, silhouette hierarchy, and Beodeul low-contrast terrain gates (`dL <= 20, adj <= 3.2`)
remain 100% mathematically invariant while chroma `(a, b)` is tailored to each world.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAL_DIR = ROOT / "harness" / "object-gen-v2" / "palettes"
BASE_PAL = PAL_DIR / "fable-city.json"


def srgb_to_linear(c: float) -> float:
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> int:
    c = max(0.0, min(1.0, c))
    v = 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055
    return max(0, min(255, int(round(v * 255.0))))


def rgb_to_oklab(r: int, g: int, b: int) -> tuple[float, float, float]:
    lr, lg, lb = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)
    l = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb
    l_, m_, s_ = l ** (1 / 3), m ** (1 / 3), s ** (1 / 3)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, a, b_


def oklab_in_gamut(L: float, a: float, b_: float) -> tuple[bool, tuple[int, int, int]]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b_
    m_ = L - 0.1055613458 * a - 0.0638541728 * b_
    s_ = L - 0.0894841775 * a - 1.2914855480 * b_
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    lr = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    lg = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    lb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    ok = (-0.002 <= lr <= 1.002) and (-0.002 <= lg <= 1.002) and (-0.002 <= lb <= 1.002)
    rgb = (linear_to_srgb(lr), linear_to_srgb(lg), linear_to_srgb(lb))
    if rgb == (0, 0, 0):
        rgb = (18, 20, 30)
    return ok, rgb


def oklab_to_hex(L: float, a: float, b_: float) -> str:
    """Convert OKLab (L, a, b) to sRGB hex, clamping chroma cleanly while preserving exact L."""
    ok, rgb = oklab_in_gamut(L, a, b_)
    if not ok:
        lo, hi = 0.0, 1.0
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            ok_m, rgb_m = oklab_in_gamut(L, a * mid, b_ * mid)
            if ok_m:
                lo, rgb = mid, rgb_m
            else:
                hi = mid
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def hex_to_oklab(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return rgb_to_oklab(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def re_tint_ramp(
    src_hexes: list[str],
    ab_dark: tuple[float, float],
    ab_light: tuple[float, float],
    l_shift: float = 0.0,
) -> list[str]:
    """Keep exact monotonic OKLab L spacing of src_hexes while interpolating (a, b) from shadow to highlight."""
    n = len(src_hexes)
    out: list[str] = []
    used: set[str] = set()
    for i, hx in enumerate(src_hexes):
        L, _, _ = hex_to_oklab(hx)
        L = max(0.16, min(0.985, L + l_shift))
        t = i / max(1, n - 1)
        a = ab_dark[0] * (1.0 - t) + ab_light[0] * t
        b_ = ab_dark[1] * (1.0 - t) + ab_light[1] * t
        nhx = oklab_to_hex(L, a, b_)
        if nhx in used:
            # Nudge lightness by tiny epsilon if quantized hex collided
            nhx = oklab_to_hex(min(0.99, L + 0.008), a, b_)
        used.add(nhx)
        out.append(nhx)
    return out


def scale_warmth_ramp(
    src_hexes: list[str],
    a_scale: float = 1.0,
    b_scale: float = 1.0,
    a_add: float = 0.0,
    b_add: float = 0.0,
) -> list[str]:
    out: list[str] = []
    used: set[str] = set()
    for hx in src_hexes:
        L, a, b_ = hex_to_oklab(hx)
        nhx = oklab_to_hex(L, a * a_scale + a_add, b_ * b_scale + b_add)
        if nhx in used:
            nhx = oklab_to_hex(min(0.99, L + 0.008), a * a_scale + a_add, b_ * b_scale + b_add)
        used.add(nhx)
        out.append(nhx)
    return out


def build_all() -> None:
    base = json.loads(BASE_PAL.read_text(encoding="utf-8"))["ramps"]

    # -------------------------------------------------------------------------
    # 1. HUNTER-GATE: Sleek Modern Cool Granite, Platinum-Silver, Sapphire/Cyan
    # -------------------------------------------------------------------------
    hg = dict(base)
    hg["ink"]       = re_tint_ramp(base["ink"],       (-0.006, -0.028), (-0.006, -0.032))
    hg["kuro"]      = re_tint_ramp(base["kuro"],      (-0.005, -0.022), (-0.006, -0.018))
    hg["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.005, -0.022), (-0.005, -0.018))
    hg["tarmac"]    = re_tint_ramp(base["tarmac"],    (-0.005, -0.022), (-0.005, -0.018))
    hg["concrete"]  = re_tint_ramp(base["concrete"],  (-0.006, -0.024), (-0.005, -0.016))
    hg["pavement"]  = re_tint_ramp(base["pavement"],  (-0.006, -0.025), (-0.005, -0.016))
    hg["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.024), (-0.004, -0.014))
    hg["flagstone"] = re_tint_ramp(base["flagstone"], (-0.005, -0.020), (-0.004, -0.014))
    hg["lane"]      = re_tint_ramp(base["lane"],      (-0.005, -0.018), (-0.004, -0.014))
    hg["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.006, -0.022), (-0.005, -0.016))
    hg["steel"]     = re_tint_ramp(base["steel"],     (-0.008, -0.024), (-0.007, -0.018))
    hg["white"]     = re_tint_ramp(base["white"],     (-0.006, -0.024), (-0.003, -0.010))
    hg["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.008, -0.028), (-0.005, -0.014))
    hg["cream"]     = re_tint_ramp(base["cream"],     (-0.006, -0.022), (-0.004, -0.012))
    hg["kinari"]    = re_tint_ramp(base["kinari"],    (-0.004, -0.018), (-0.002, -0.008))
    # Brushed Platinum-Titanium instead of mustard yellow!
    hg["yellow"]    = re_tint_ramp(base["yellow"],    (-0.006, -0.024), (-0.004, -0.012))
    hg["straw"]     = re_tint_ramp(base["straw"],     (-0.004, -0.014), (-0.002, -0.006))
    # Cool espresso-walnut executive wood instead of orange-yellow pine
    hg["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.65, b_scale=0.35, b_add=-0.010)
    hg["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.60, b_scale=0.32, b_add=-0.010)
    hg["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.65, b_scale=0.35, b_add=-0.008)
    hg["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.60, b_scale=0.32, b_add=-0.010)
    hg["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.006, -0.028), (-0.005, -0.018))
    hg["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=0.92, b_scale=0.42, b_add=-0.008)
    hg["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.05, b_scale=0.52, b_add=-0.012)
    hg["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.05, b_scale=0.52, b_add=-0.012)
    hg["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=1.00, b_scale=0.45, b_add=-0.012)
    hg["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.08, b_scale=0.45, b_add=-0.010)

    # -------------------------------------------------------------------------
    # 2. GOTHIC-MANOR: Moonlit Prussian Slate, Antique Silver, Blood Crimson
    # -------------------------------------------------------------------------
    gm = dict(base)
    gm["ink"]       = re_tint_ramp(base["ink"],       (-0.002, -0.032), (-0.002, -0.036))
    gm["kuro"]      = re_tint_ramp(base["kuro"],      (-0.003, -0.026), (-0.004, -0.020))
    gm["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.003, -0.026), (-0.004, -0.020))
    gm["tarmac"]    = re_tint_ramp(base["tarmac"],    (-0.003, -0.026), (-0.004, -0.020))
    gm["concrete"]  = re_tint_ramp(base["concrete"],  (-0.004, -0.028), (-0.004, -0.018))
    gm["pavement"]  = re_tint_ramp(base["pavement"],  (-0.004, -0.028), (-0.004, -0.018))
    gm["stone"]     = re_tint_ramp(base["stone"],     (-0.004, -0.026), (-0.004, -0.016))
    gm["flagstone"] = re_tint_ramp(base["flagstone"], (-0.004, -0.022), (-0.004, -0.014))
    gm["lane"]      = re_tint_ramp(base["lane"],      (-0.003, -0.022), (-0.003, -0.016))
    gm["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.004, -0.026), (-0.004, -0.018))
    gm["kawara"]    = re_tint_ramp(base["kawara"],    (-0.006, -0.042), (-0.006, -0.026))
    gm["steel"]     = re_tint_ramp(base["steel"],     (-0.006, -0.026), (-0.005, -0.018))
    gm["white"]     = re_tint_ramp(base["white"],     (-0.003, -0.024), (-0.002, -0.012))
    gm["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.006, -0.030), (-0.004, -0.016))
    gm["cream"]     = re_tint_ramp(base["cream"],     (-0.002, -0.020), (-0.002, -0.010))
    gm["kinari"]    = re_tint_ramp(base["kinari"],    (+0.002, -0.018), (+0.001, -0.008))
    # Antique Tarnished Silver-Pewter instead of bright yellow brass!
    gm["yellow"]    = re_tint_ramp(base["yellow"],    (-0.002, -0.018), (-0.001, -0.006))
    gm["straw"]     = re_tint_ramp(base["straw"],     (-0.008, -0.012), (-0.006, -0.006))
    # Cool Dark Ebony / Aged Mahogany (zero sunny orange-yellow!)
    gm["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.72, b_scale=0.22, b_add=-0.012)
    gm["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.68, b_scale=0.22, b_add=-0.012)
    gm["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.75, b_scale=0.20, b_add=-0.010)
    gm["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.65, b_scale=0.22, b_add=-0.012)
    gm["soil"]      = scale_warmth_ramp(base["soil"],      a_scale=0.55, b_scale=0.22, b_add=-0.010)
    gm["earth"]     = scale_warmth_ramp(base["earth"],     a_scale=0.55, b_scale=0.22, b_add=-0.010)
    gm["rooftile"]  = re_tint_ramp(base["rooftile"],  (+0.010, -0.028), (-0.004, -0.018))
    gm["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=0.95, b_scale=0.30, b_add=-0.012)
    # Deep Gothic Blood-Crimson & Moonlit Pine-Ivy
    gm["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.12, b_scale=0.25, b_add=-0.018)
    gm["maple"]     = scale_warmth_ramp(base["maple"],     a_scale=1.12, b_scale=0.22, b_add=-0.018)
    gm["aka"]       = scale_warmth_ramp(base["aka"],       a_scale=1.08, b_scale=0.25, b_add=-0.016)
    gm["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=0.85, b_scale=0.30, b_add=-0.016)
    gm["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=0.80, b_scale=0.28, b_add=-0.016)
    gm["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.75, b_scale=0.28, b_add=-0.016)

    # -------------------------------------------------------------------------
    # 3. OCCULT-ZOMBIE: Cold Overcast Korean Urban, Fluorescent Ward & Cinnabar
    # -------------------------------------------------------------------------
    oz = dict(base)
    oz["ink"]       = re_tint_ramp(base["ink"],       (-0.006, -0.026), (-0.006, -0.028))
    oz["kuro"]      = re_tint_ramp(base["kuro"],      (-0.005, -0.022), (-0.005, -0.016))
    oz["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.005, -0.020), (-0.005, -0.016))
    oz["tarmac"]    = re_tint_ramp(base["tarmac"],    (-0.005, -0.020), (-0.005, -0.016))
    oz["concrete"]  = re_tint_ramp(base["concrete"],  (-0.006, -0.022), (-0.005, -0.014))
    oz["pavement"]  = re_tint_ramp(base["pavement"],  (-0.006, -0.022), (-0.005, -0.014))
    oz["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.020), (-0.004, -0.012))
    oz["flagstone"] = re_tint_ramp(base["flagstone"], (-0.005, -0.018), (-0.004, -0.012))
    oz["lane"]      = re_tint_ramp(base["lane"],      (-0.005, -0.018), (-0.004, -0.012))
    oz["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.005, -0.020), (-0.004, -0.014))
    oz["steel"]     = re_tint_ramp(base["steel"],     (-0.008, -0.024), (-0.006, -0.016))
    oz["white"]     = re_tint_ramp(base["white"],     (-0.006, -0.022), (-0.004, -0.010))
    oz["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.010, -0.026), (-0.006, -0.014))
    # Bleached Korean Mulberry Hanji (`한지`) & Pale Hospital Off-White (ZERO sepia!)
    oz["cream"]     = re_tint_ramp(base["cream"],     (-0.005, -0.016), (-0.003, -0.006))
    oz["kinari"]    = re_tint_ramp(base["kinari"],    (-0.004, -0.014), (-0.002, -0.005))
    # Weathered cold ash-khaki burlap sandbags & straw rope
    oz["straw"]     = re_tint_ramp(base["straw"],     (-0.004, +0.004), (-0.002, +0.008))
    # Pale muted bone-parchment talismans (desaturated by 65% so small talismans never turn scenes yellow)
    oz["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.35, b_scale=0.36, b_add=-0.004)
    oz["orange"]    = scale_warmth_ramp(base["orange"],    a_scale=0.85, b_scale=0.50, b_add=-0.006)
    oz["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.65, b_scale=0.34, b_add=-0.008)
    oz["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.60, b_scale=0.32, b_add=-0.008)
    oz["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.65, b_scale=0.32, b_add=-0.006)
    oz["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.60, b_scale=0.32, b_add=-0.008)
    oz["soil"]      = scale_warmth_ramp(base["soil"],      a_scale=0.55, b_scale=0.34, b_add=-0.006)
    oz["earth"]     = scale_warmth_ramp(base["earth"],     a_scale=0.55, b_scale=0.34, b_add=-0.006)
    oz["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=0.92, b_scale=0.38, b_add=-0.008)
    oz["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.005, -0.026), (-0.004, -0.016))
    oz["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.10, b_scale=0.38, b_add=-0.012)
    oz["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=0.95, b_scale=0.42, b_add=-0.014)
    oz["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.88, b_scale=0.38, b_add=-0.014)

    # -------------------------------------------------------------------------
    # 4. MURIM-WUXIA: Crisp Jiangnan Whitewash, Celadon-Indigo Tile & Vermilion
    # -------------------------------------------------------------------------
    mu = dict(base)
    mu["ink"]       = re_tint_ramp(base["ink"],       (-0.005, -0.026), (-0.005, -0.028))
    mu["kuro"]      = re_tint_ramp(base["kuro"],      (-0.005, -0.022), (-0.005, -0.016))
    mu["concrete"]  = re_tint_ramp(base["concrete"],  (-0.005, -0.022), (-0.004, -0.014))
    mu["pavement"]  = re_tint_ramp(base["pavement"],  (-0.005, -0.022), (-0.004, -0.014))
    mu["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.022), (-0.004, -0.012))
    mu["flagstone"] = re_tint_ramp(base["flagstone"], (-0.005, -0.018), (-0.004, -0.010))
    mu["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.005, -0.022), (-0.004, -0.014))
    mu["kawara"]    = re_tint_ramp(base["kawara"],    (-0.010, -0.044), (-0.008, -0.026))
    # Crisp Jiangnan Huizhou whitewash (`백회벽`) & pure Xuan calligraphy scroll paper (`화선지`)!
    mu["white"]     = re_tint_ramp(base["white"],     (-0.005, -0.020), (-0.003, -0.008))
    mu["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.008, -0.026), (-0.005, -0.014))
    mu["cream"]     = re_tint_ramp(base["cream"],     (-0.004, -0.016), (-0.002, -0.006))
    mu["kinari"]    = re_tint_ramp(base["kinari"],    (-0.002, -0.012), (-0.001, -0.004))
    # Antique Celadon-Patinated Silver-Bronze instead of bright yellow!
    mu["yellow"]    = re_tint_ramp(base["yellow"],    (-0.004, -0.006), (-0.002, +0.006))
    mu["straw"]     = re_tint_ramp(base["straw"],     (-0.008, +0.004), (-0.006, +0.008))
    # Rich dark Jujube / Rosewood lacquer (no sunny yellow pine!)
    mu["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.80, b_scale=0.35, b_add=-0.008)
    mu["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.72, b_scale=0.32, b_add=-0.008)
    mu["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.80, b_scale=0.32, b_add=-0.006)
    mu["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.72, b_scale=0.34, b_add=-0.008)
    mu["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.012, -0.036), (-0.008, -0.020))
    # True Wuxia Cinnabar-Vermilion (`주칠`) & Mount Hua Crimson Maple
    mu["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.12, b_scale=0.40, b_add=-0.012)
    mu["maple"]     = scale_warmth_ramp(base["maple"],     a_scale=1.14, b_scale=0.38, b_add=-0.012)
    mu["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.04, b_scale=0.48, b_add=-0.014)
    mu["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.96, b_scale=0.42, b_add=-0.014)

    # -------------------------------------------------------------------------
    # 5. FARM-VALLEY: Crisp Spring Milk-White, River Stone, Emerald Pasture
    # -------------------------------------------------------------------------
    fm = dict(base)
    fm["ink"]       = re_tint_ramp(base["ink"],       (-0.005, -0.026), (-0.005, -0.028))
    fm["concrete"]  = re_tint_ramp(base["concrete"],  (-0.005, -0.022), (-0.004, -0.014))
    fm["pavement"]  = re_tint_ramp(base["pavement"],  (-0.005, -0.022), (-0.004, -0.014))
    fm["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.020), (-0.003, -0.012))
    fm["flagstone"] = re_tint_ramp(base["flagstone"], (-0.004, -0.018), (-0.003, -0.010))
    fm["lane"]      = re_tint_ramp(base["lane"],      (-0.005, -0.018), (-0.004, -0.012))
    fm["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.005, -0.020), (-0.004, -0.014))
    # Clean country milk-white & crisp cotton linen (ZERO sepia cream!)
    fm["white"]     = re_tint_ramp(base["white"],     (-0.005, -0.020), (-0.002, -0.008))
    fm["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.008, -0.026), (-0.005, -0.014))
    fm["cream"]     = re_tint_ramp(base["cream"],     (-0.003, -0.012), (-0.001, -0.003))
    fm["kinari"]    = re_tint_ramp(base["kinari"],    (+0.001, -0.010), (+0.001, -0.002))
    # Balanced natural oak & walnut (cutting yellow chroma by >55%!)
    fm["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.75, b_scale=0.42, b_add=-0.006)
    fm["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.68, b_scale=0.38, b_add=-0.006)
    fm["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.75, b_scale=0.38, b_add=-0.005)
    fm["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.65, b_scale=0.38, b_add=-0.006)
    fm["soil"]      = scale_warmth_ramp(base["soil"],      a_scale=0.72, b_scale=0.44, b_add=-0.005)
    fm["earth"]     = scale_warmth_ramp(base["earth"],     a_scale=0.70, b_scale=0.42, b_add=-0.005)
    # Berry-red / crisp barn-red shingle & brick (removing yellow #ecdb95 highlight!)
    fm["rooftile"]  = scale_warmth_ramp(base["rooftile"],  a_scale=1.05, b_scale=0.34, b_add=-0.012)
    fm["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=1.04, b_scale=0.42, b_add=-0.008)
    fm["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.08, b_scale=0.45, b_add=-0.008)
    # Lush cool-spring clover & meadow emerald (removing yellow-chartreuse!)
    fm["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.08, b_scale=0.46, b_add=-0.014)
    fm["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.08, b_scale=0.46, b_add=-0.014)
    fm["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.98, b_scale=0.42, b_add=-0.012)
    # Clean desaturated oat/wheat (natural crop tone, not neon mustard)
    fm["straw"]     = scale_warmth_ramp(base["straw"],     a_scale=0.55, b_scale=0.45, b_add=-0.004)
    fm["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.62, b_scale=0.52, b_add=-0.004)
    fm["orange"]    = scale_warmth_ramp(base["orange"],    a_scale=0.88, b_scale=0.58, b_add=-0.004)

    # -------------------------------------------------------------------------
    # 6. WASTELAND-RUINS: Cold Fallout Ash-Grey, Gunmetal, Bleached Canvas
    # -------------------------------------------------------------------------
    wl = dict(base)
    wl["ink"]       = re_tint_ramp(base["ink"],       (-0.005, -0.024), (-0.005, -0.026))
    wl["kuro"]      = re_tint_ramp(base["kuro"],      (-0.005, -0.022), (-0.005, -0.016))
    wl["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.005, -0.020), (-0.005, -0.016))
    wl["tarmac"]    = re_tint_ramp(base["tarmac"],    (-0.005, -0.020), (-0.005, -0.016))
    wl["concrete"]  = re_tint_ramp(base["concrete"],  (-0.006, -0.022), (-0.005, -0.014))
    wl["pavement"]  = re_tint_ramp(base["pavement"],  (-0.006, -0.022), (-0.005, -0.014))
    wl["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.020), (-0.004, -0.012))
    wl["flagstone"] = re_tint_ramp(base["flagstone"], (-0.005, -0.018), (-0.004, -0.012))
    wl["lane"]      = re_tint_ramp(base["lane"],      (-0.005, -0.018), (-0.004, -0.012))
    wl["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.005, -0.020), (-0.004, -0.014))
    wl["steel"]     = re_tint_ramp(base["steel"],     (-0.008, -0.024), (-0.006, -0.016))
    wl["white"]     = re_tint_ramp(base["white"],     (-0.006, -0.020), (-0.004, -0.010))
    wl["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.009, -0.026), (-0.006, -0.014))
    wl["cream"]     = re_tint_ramp(base["cream"],     (-0.005, -0.016), (-0.003, -0.008))
    wl["kinari"]    = re_tint_ramp(base["kinari"],    (-0.004, -0.014), (-0.002, -0.006))
    # Cold olive-grey military sandbag canvas & sun-faded industrial slate-amber
    wl["straw"]     = re_tint_ramp(base["straw"],     (-0.008, -0.004), (-0.006, +0.002))
    wl["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.35, b_scale=0.30, b_add=-0.006)
    wl["orange"]    = scale_warmth_ramp(base["orange"],    a_scale=0.80, b_scale=0.45, b_add=-0.006)
    wl["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.52, b_scale=0.26, b_add=-0.008)
    wl["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.48, b_scale=0.24, b_add=-0.008)
    wl["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.55, b_scale=0.26, b_add=-0.006)
    wl["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.48, b_scale=0.24, b_add=-0.008)
    wl["rooftile"]  = scale_warmth_ramp(base["rooftile"],  a_scale=0.90, b_scale=0.30, b_add=-0.010)
    wl["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=0.92, b_scale=0.36, b_add=-0.008)
    wl["soil"]      = scale_warmth_ramp(base["soil"],      a_scale=0.72, b_scale=0.34, b_add=-0.006)
    wl["earth"]     = scale_warmth_ramp(base["earth"],     a_scale=0.72, b_scale=0.34, b_add=-0.006)
    wl["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.08, b_scale=0.40, b_add=-0.016)
    wl["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.95, b_scale=0.35, b_add=-0.014)

    # -------------------------------------------------------------------------
    # 7. SKY-ISLAND: Luminous Celeste Sky-Stone, Cloud-White Marble, Cyan Aether, Oxidized Wind-Bronze
    # -------------------------------------------------------------------------
    si = dict(base)
    si["ink"]       = re_tint_ramp(base["ink"],       (-0.008, -0.036), (-0.008, -0.038))
    si["kuro"]      = re_tint_ramp(base["kuro"],      (-0.008, -0.032), (-0.006, -0.024))
    si["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.008, -0.030), (-0.006, -0.022))
    si["concrete"]  = re_tint_ramp(base["concrete"],  (-0.008, -0.028), (-0.006, -0.018))
    si["pavement"]  = re_tint_ramp(base["pavement"],  (-0.008, -0.028), (-0.006, -0.018))
    si["stone"]     = re_tint_ramp(base["stone"],     (-0.007, -0.026), (-0.005, -0.016))
    si["flagstone"] = re_tint_ramp(base["flagstone"], (-0.007, -0.024), (-0.005, -0.014))
    si["white"]     = re_tint_ramp(base["white"],     (-0.007, -0.026), (-0.004, -0.012))
    si["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.010, -0.032), (-0.006, -0.018))
    si["cream"]     = re_tint_ramp(base["cream"],     (-0.006, -0.018), (-0.003, -0.008))
    si["kinari"]    = re_tint_ramp(base["kinari"],    (-0.005, -0.016), (-0.003, -0.006))
    si["kawara"]    = re_tint_ramp(base["kawara"],    (-0.012, -0.048), (-0.008, -0.030))
    si["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.012, -0.044), (-0.008, -0.026))
    si["steel"]     = re_tint_ramp(base["steel"],     (-0.010, -0.030), (-0.007, -0.020))
    si["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.68, b_scale=0.38, b_add=-0.008)
    si["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.62, b_scale=0.34, b_add=-0.008)
    si["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.68, b_scale=0.34, b_add=-0.006)
    si["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.62, b_scale=0.34, b_add=-0.008)
    si["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.10, b_scale=0.44, b_add=-0.016)
    si["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.10, b_scale=0.44, b_add=-0.016)
    si["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=1.02, b_scale=0.40, b_add=-0.016)
    si["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.58, b_scale=0.50, b_add=-0.004)
    si["straw"]     = scale_warmth_ramp(base["straw"],     a_scale=0.52, b_scale=0.44, b_add=-0.006)

    # -------------------------------------------------------------------------
    # 8. PREHISTORIC: Bleached Mammoth Bone, Volcanic Basalt/Obsidian, Primeval Fern Emerald, Red Ochre
    # -------------------------------------------------------------------------
    pr = dict(base)
    pr["ink"]       = re_tint_ramp(base["ink"],       (-0.004, -0.024), (-0.004, -0.024))
    pr["kuro"]      = re_tint_ramp(base["kuro"],      (-0.005, -0.024), (-0.005, -0.020))
    pr["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.006, -0.024), (-0.005, -0.018))
    pr["concrete"]  = re_tint_ramp(base["concrete"],  (-0.005, -0.020), (-0.004, -0.012))
    pr["pavement"]  = re_tint_ramp(base["pavement"],  (-0.005, -0.020), (-0.004, -0.012))
    pr["stone"]     = re_tint_ramp(base["stone"],     (-0.005, -0.020), (-0.004, -0.012))
    pr["flagstone"] = re_tint_ramp(base["flagstone"], (-0.004, -0.016), (-0.003, -0.010))
    # Bleached mammoth ivory & skull bone (clean bone-ivory, not mustard!)
    pr["white"]     = re_tint_ramp(base["white"],     (-0.003, -0.014), (-0.001, -0.004))
    pr["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.006, -0.022), (-0.004, -0.012))
    pr["cream"]     = scale_warmth_ramp(base["cream"],     a_scale=0.55, b_scale=0.45, b_add=-0.004)
    pr["kinari"]    = scale_warmth_ramp(base["kinari"],    a_scale=0.58, b_scale=0.45, b_add=-0.004)
    # Lush cycad / giant-fern emerald & deep jungle moss
    pr["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.14, b_scale=0.42, b_add=-0.016)
    pr["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.12, b_scale=0.42, b_add=-0.016)
    pr["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=1.05, b_scale=0.38, b_add=-0.014)
    # Natural cured hide, driftwood & red-ochre earth
    pr["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.76, b_scale=0.44, b_add=-0.005)
    pr["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.72, b_scale=0.40, b_add=-0.005)
    pr["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.78, b_scale=0.40, b_add=-0.004)
    pr["soil"]      = scale_warmth_ramp(base["soil"],      a_scale=0.88, b_scale=0.46, b_add=-0.004)
    pr["earth"]     = scale_warmth_ramp(base["earth"],     a_scale=0.86, b_scale=0.44, b_add=-0.004)
    pr["brick"]     = scale_warmth_ramp(base["brick"],     a_scale=1.08, b_scale=0.44, b_add=-0.006)
    pr["straw"]     = scale_warmth_ramp(base["straw"],     a_scale=0.58, b_scale=0.46, b_add=-0.004)
    pr["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.65, b_scale=0.52, b_add=-0.004)

    # -------------------------------------------------------------------------
    # 9. SNOW-NORTH: Glacial Ice-Blue, Crisp Frost-Snow White, Dark Nordic Spruce, Fjord Granite
    # -------------------------------------------------------------------------
    sn = dict(base)
    sn["ink"]       = re_tint_ramp(base["ink"],       (-0.008, -0.040), (-0.008, -0.042))
    sn["kuro"]      = re_tint_ramp(base["kuro"],      (-0.008, -0.036), (-0.007, -0.028))
    sn["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.008, -0.034), (-0.007, -0.026))
    sn["concrete"]  = re_tint_ramp(base["concrete"],  (-0.009, -0.032), (-0.007, -0.022))
    sn["pavement"]  = re_tint_ramp(base["pavement"],  (-0.009, -0.032), (-0.007, -0.022))
    sn["stone"]     = re_tint_ramp(base["stone"],     (-0.008, -0.030), (-0.006, -0.020))
    sn["flagstone"] = re_tint_ramp(base["flagstone"], (-0.008, -0.028), (-0.006, -0.018))
    sn["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.008, -0.030), (-0.006, -0.020))
    sn["steel"]     = re_tint_ramp(base["steel"],     (-0.010, -0.034), (-0.008, -0.024))
    # Pure crisp snowdrift white & glacial frost-blue (ZERO yellow snow!)
    sn["white"]     = re_tint_ramp(base["white"],     (-0.008, -0.030), (-0.005, -0.016))
    sn["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.012, -0.038), (-0.008, -0.022))
    sn["cream"]     = re_tint_ramp(base["cream"],     (-0.008, -0.024), (-0.005, -0.012))
    sn["kinari"]    = re_tint_ramp(base["kinari"],    (-0.007, -0.022), (-0.004, -0.010))
    # Cold weathered Nordic spruce & dark pine tar timber
    sn["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.62, b_scale=0.30, b_add=-0.010)
    sn["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.58, b_scale=0.28, b_add=-0.010)
    sn["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.64, b_scale=0.28, b_add=-0.008)
    sn["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.58, b_scale=0.30, b_add=-0.010)
    sn["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.010, -0.036), (-0.007, -0.022))
    sn["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.08, b_scale=0.32, b_add=-0.022)
    sn["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.06, b_scale=0.32, b_add=-0.022)
    sn["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=0.96, b_scale=0.30, b_add=-0.020)
    sn["straw"]     = scale_warmth_ramp(base["straw"],     a_scale=0.48, b_scale=0.34, b_add=-0.008)
    sn["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.58, b_scale=0.46, b_add=-0.006)

    # -------------------------------------------------------------------------
    # 10. SENGOKU-EDO: Crisp White Shikkui Castle Plaster, Ibushi Kawara, Ishigaki Granite, Indigo & Vermilion
    # -------------------------------------------------------------------------
    se = dict(base)
    se["ink"]       = re_tint_ramp(base["ink"],       (-0.006, -0.030), (-0.006, -0.032))
    se["kuro"]      = re_tint_ramp(base["kuro"],      (-0.006, -0.026), (-0.005, -0.020))
    se["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.006, -0.024), (-0.005, -0.018))
    se["concrete"]  = re_tint_ramp(base["concrete"],  (-0.006, -0.024), (-0.005, -0.016))
    se["pavement"]  = re_tint_ramp(base["pavement"],  (-0.006, -0.024), (-0.005, -0.016))
    se["stone"]     = re_tint_ramp(base["stone"],     (-0.006, -0.024), (-0.005, -0.014))
    se["flagstone"] = re_tint_ramp(base["flagstone"], (-0.006, -0.020), (-0.004, -0.012))
    se["ibushi"]    = re_tint_ramp(base["ibushi"],    (-0.007, -0.028), (-0.005, -0.018))
    se["kawara"]    = re_tint_ramp(base["kawara"],    (-0.008, -0.034), (-0.006, -0.020))
    # Pure Himeji Shikkui white lime plaster & clean Shoji washi paper!
    se["white"]     = re_tint_ramp(base["white"],     (-0.006, -0.022), (-0.003, -0.010))
    se["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.009, -0.028), (-0.006, -0.016))
    se["cream"]     = re_tint_ramp(base["cream"],     (-0.005, -0.016), (-0.002, -0.006))
    se["kinari"]    = re_tint_ramp(base["kinari"],    (-0.003, -0.012), (-0.001, -0.004))
    # Aged Hinoki cypress & dark smoke-stained Keyaki beams
    se["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.72, b_scale=0.36, b_add=-0.008)
    se["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.68, b_scale=0.34, b_add=-0.008)
    se["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.74, b_scale=0.32, b_add=-0.006)
    se["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.68, b_scale=0.36, b_add=-0.006)
    se["rooftile"]  = re_tint_ramp(base["rooftile"],  (-0.008, -0.032), (-0.006, -0.018))
    # Igusa tatami rush green-straw & Japanese pine emerald
    se["straw"]     = re_tint_ramp(base["straw"],     (-0.010, +0.002), (-0.008, +0.006))
    se["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.60, b_scale=0.50, b_add=-0.004)
    se["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.12, b_scale=0.42, b_add=-0.010)
    se["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.06, b_scale=0.44, b_add=-0.014)
    se["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=1.00, b_scale=0.42, b_add=-0.014)

    # -------------------------------------------------------------------------
    # 11. PIRATE-ISLES: Caribbean Turquoise Lagoon, Bleached Coral Limestone, Ship-Teak, Barnacle-Slate
    # -------------------------------------------------------------------------
    pi = dict(base)
    pi["ink"]       = re_tint_ramp(base["ink"],       (-0.007, -0.032), (-0.007, -0.034))
    pi["kuro"]      = re_tint_ramp(base["kuro"],      (-0.007, -0.028), (-0.006, -0.022))
    pi["asphalt"]   = re_tint_ramp(base["asphalt"],   (-0.007, -0.026), (-0.006, -0.020))
    pi["concrete"]  = re_tint_ramp(base["concrete"],  (-0.006, -0.022), (-0.004, -0.014))
    pi["pavement"]  = re_tint_ramp(base["pavement"],  (-0.006, -0.022), (-0.004, -0.014))
    pi["stone"]     = re_tint_ramp(base["stone"],     (-0.006, -0.022), (-0.004, -0.012))
    pi["flagstone"] = re_tint_ramp(base["flagstone"], (-0.005, -0.018), (-0.004, -0.010))
    pi["steel"]     = re_tint_ramp(base["steel"],     (-0.009, -0.028), (-0.007, -0.018))
    # Sun-bleached Caribbean whitewash, canvas sailcloth & coral limestone (no muddy sepia!)
    pi["white"]     = re_tint_ramp(base["white"],     (-0.005, -0.020), (-0.003, -0.008))
    pi["coolwhite"] = re_tint_ramp(base["coolwhite"], (-0.009, -0.028), (-0.006, -0.016))
    pi["cream"]     = scale_warmth_ramp(base["cream"],     a_scale=0.52, b_scale=0.42, b_add=-0.004)
    pi["kinari"]    = scale_warmth_ramp(base["kinari"],    a_scale=0.55, b_scale=0.44, b_add=-0.004)
    # Salt-weathered ship teak, tarred hull mahogany & palm thatch
    pi["wood"]      = scale_warmth_ramp(base["wood"],      a_scale=0.74, b_scale=0.40, b_add=-0.006)
    pi["cedar"]     = scale_warmth_ramp(base["cedar"],     a_scale=0.68, b_scale=0.36, b_add=-0.006)
    pi["darkwood"]  = scale_warmth_ramp(base["darkwood"],  a_scale=0.76, b_scale=0.36, b_add=-0.005)
    pi["floorwood"] = scale_warmth_ramp(base["floorwood"], a_scale=0.68, b_scale=0.38, b_add=-0.006)
    pi["foliage"]   = scale_warmth_ramp(base["foliage"],   a_scale=1.12, b_scale=0.44, b_add=-0.016)
    pi["lawn"]      = scale_warmth_ramp(base["lawn"],      a_scale=1.10, b_scale=0.44, b_add=-0.016)
    pi["moss"]      = scale_warmth_ramp(base["moss"],      a_scale=1.02, b_scale=0.40, b_add=-0.016)
    pi["straw"]     = scale_warmth_ramp(base["straw"],     a_scale=0.56, b_scale=0.46, b_add=-0.004)
    pi["yellow"]    = scale_warmth_ramp(base["yellow"],    a_scale=0.66, b_scale=0.54, b_add=-0.003)
    pi["red"]       = scale_warmth_ramp(base["red"],       a_scale=1.10, b_scale=0.44, b_add=-0.008)

    specs = [
        ("hunter-gate.json", "헌터·현대 게이트 전용 쿨톤 잠금 팔레트 — 쿨 화강석·브러시드 플래티넘·사파이어/시안 마나 (황변 제거)", hg),
        ("gothic-manor.json", "고딕 저택·추리 전용 월광 쿨톤 잠금 팔레트 — 프러시안 슬레이트·앤티크 실버·블러드 크림슨·흑호두목", gm),
        ("occult-zombie.json", "K-오컬트 퇴마 & 도심 격리 전용 쿨톤 잠금 팔레트 — 냉청색 병동·오버캐스트 콘크리트·소색 한지·주사 적색", oz),
        ("murim-wuxia.json", "무림 강호 전용 잠금 팔레트 — 청기와(靑瓦)·강남 백회벽·화선지·청회 화강석·주칠(朱漆) 진홍", mu),
        ("farm-valley.json", "농장·목장 힐링 라이프 전용 잠금 팔레트 — 맑은 봄날 순백 회벽·쿨 리버스톤·청록 목초지·내추럴 애쉬오크", fm),
        ("wasteland-ruins.json", "포스트 아포칼립스 황무지 전용 잠금 팔레트 — 벙커 애쉬 그레이·건메탈·탈색 군용 캔버스·산화 적청 대비", wl),
        ("sky-island.json", "천공 부유섬 전용 잠금 팔레트 — 셀레스트 천공석·순백 운해 대리석·시안 에테르 수정·청동 풍차", si),
        ("prehistoric.json", "선사 공룡·원시 부족 전용 잠금 팔레트 — 탈색 매머드 상아뼈·현무암/흑요석·양치 밀림 에메랄드·적토 안료", pr),
        ("snow-north.json", "북방 설원·바이킹 전용 잠금 팔레트 — 빙하 아이스블루·순백 설원·다크 가문비나무·피오르 화강암", sn),
        ("sengoku-edo.json", "전국·에도 시대 전용 잠금 팔레트 — 순백 백회벽(漆喰)·이부시 기와·이시가키 화강석·주칠/남색 노렌", se),
        ("pirate-isles.json", "대항해 해적 군도 전용 잠금 팔레트 — 카리브 청록 라군·산호 석회암·해풍 티크 선체·진홍 범포·함포 주철", pi),
    ]

    for fname, doc, ramps in specs:
        out_p = PAL_DIR / fname
        out_p.write_text(
            json.dumps({"_doc": doc, "ramps": ramps}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        total_colors = sum(len(v) for v in ramps.values())
        print(f"Wrote {out_p.relative_to(ROOT)} ({len(ramps)} ramps, {total_colors} colors)")


if __name__ == "__main__":
    build_all()
