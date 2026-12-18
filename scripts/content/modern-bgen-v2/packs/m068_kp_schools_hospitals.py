"""Global Modern 2,000 Pack `m068_kp_schools_hospitals` (North Korean Schools, Universities, Hospitals & Sports Halls — 20 Buildings).

Generates:
  - 6 bespoke verified 16px modular parts (`m068_*`, strictly architectural — zero political portraits or slogans) into:
      tiledata/modern-city/global2000/packs/m068_kp_schools_hospitals/parts/
  - 20 distinct North Korean schools, universities, hospitals & sports halls into:
      tiledata/modern-city/global2000/packs/m068_kp_schools_hospitals/

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px)
  - True 2-layer compilation (pixelDiff=0 vs flat)
  - >= 2 roof rows on every building massing volume
  - Grounded rooftop props ONLY on solid roof cells (zero floating components)
  - Flush bottom-row `doorEvents` with zero opening overlaps
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m068_kp_schools_hospitals"
PACK_CODE = "m068"
REGION = "kp"
PACK_TITLE = "북한 학교·대학·병원·체육관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single 8-Connected Component Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _check_single_8conn(im: Image.Image, pid: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, found {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m068_*` — Strictly Architectural)
# ---------------------------------------------------------------------------

def make_m068_prop_rink_shell_4x2() -> Image.Image:
    """64x32 Pyongyang modernist pleated parabolic ribbed concrete-and-glass ice-rink shell vault."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)

    # 1. Grounded concrete ring beam & pastel-teal curb plinth (y=26..31)
    _fill(im, 2, 29, 62, 32, rc("concrete", 1))
    _fill(im, 3, 28, 61, 31, rc("concrete", 4))
    _fill(im, 4, 27, 60, 29, rc("coolwhite", 5))
    _fill(im, 4, 26, 60, 27, rc("teal", 3))

    # 2. Clerestory arena glazing band beneath folded shell overhang (y=21..26)
    _fill(im, 3, 21, 61, 26, rc("teal", 1))
    _fill(im, 4, 22, 60, 26, rc("glass", 3))
    for gx in range(5, 59, 4):
        _fill(im, gx, 22, gx + 3, 25, rc("glass", 5 if gx < 32 else 4))
        _set(im, gx, 22, rc("glass", 6))
        _fill(im, gx + 3, 22, gx + 4, 26, rc("coolwhite", 4))  # slender concrete rib piers

    # 3. Expressive pleated parabolic folded concrete shell rising to central lantern ring (y=6..21)
    shell_rows = [
        (21, 2, 62), (20, 3, 61), (19, 4, 60), (18, 5, 59),
        (17, 6, 58), (16, 7, 57), (15, 9, 55), (14, 10, 54),
        (13, 12, 52), (12, 13, 51), (11, 15, 49), (10, 16, 48),
        (9, 18, 46), (8, 19, 45), (7, 21, 43), (6, 22, 42),
    ]
    for y, x0, x1 in shell_rows:
        _fill(im, x0, y, x1, y + 1, rc("concrete", 1))
        span = max(1, x1 - x0 - 2)
        for x in range(x0 + 1, x1 - 1):
            frac = (x - (x0 + 1)) / span
            # 9 radial structural pleats converging toward crown
            pleat = int(frac * 18) % 2
            if frac < 0.35:
                col = rc("white", 6) if pleat == 0 else rc("coolwhite", 4)
            elif frac < 0.68:
                col = rc("coolwhite", 5) if pleat == 0 else rc("concrete", 4)
            else:
                col = rc("concrete", 4) if pleat == 0 else rc("concrete", 2)
            _set(im, x, y, col)
        # Subtle teal ridge-fold catchlights on outer shoulders
        if x1 - x0 > 6:
            _set(im, x0 + 1, y, rc("teal", 4))
            _set(im, x1 - 2, y, rc("teal", 2))

    # 4. Central tension-ring lantern skylight cap (y=3..6)
    _fill(im, 21, 5, 43, 7, rc("teal", 1))
    _fill(im, 22, 5, 42, 6, rc("teal", 4))
    _fill(im, 24, 3, 40, 5, rc("concrete", 1))
    _fill(im, 25, 4, 39, 5, rc("glass", 5))
    _fill(im, 26, 3, 38, 4, rc("white", 6))
    return im


def make_m068_prop_arena_arch_3x2() -> Image.Image:
    """48x32 Modernist arched concrete-and-glass gymnasium / natatorium skylight barrel vault."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)

    # 1. Grounded stepped concrete & teal curb plinth (y=26..31)
    _fill(im, 2, 29, 46, 32, rc("concrete", 1))
    _fill(im, 3, 28, 45, 31, rc("concrete", 5))
    _fill(im, 3, 26, 45, 28, rc("teal", 2))
    _fill(im, 4, 26, 44, 27, rc("teal", 4))

    # 2. Barrel-vault glazed skylight bays + arched concrete-teal structural ribs (y=7..26)
    vault_rows = [
        (7, 8, 40), (8, 6, 42), (9, 5, 43), (10, 4, 44), (11, 4, 44),
        (12, 3, 45), (13, 3, 45), (14, 3, 45), (15, 3, 45), (16, 3, 45),
        (17, 3, 45), (18, 3, 45), (19, 3, 45), (20, 3, 45), (21, 3, 45),
        (22, 3, 45), (23, 3, 45), (24, 3, 45), (25, 3, 45),
    ]
    for y, x0, x1 in vault_rows:
        _fill(im, x0, y, x1, y + 1, rc("teal", 1))
        for x in range(x0 + 1, x1 - 1):
            if y < 13:
                col = rc("glass", 6) if x < 24 else rc("glass", 5)
            elif y < 19:
                col = rc("glass", 5) if x < 26 else rc("glass", 4)
            else:
                col = rc("glass", 4) if x < 28 else rc("glass", 3)
            _set(im, x, y, col)
        # Curved concrete & teal structural arch ribs across vault
        for rx in (11, 19, 28, 36):
            if x0 + 1 < rx < x1 - 2:
                _set(im, rx, y, rc("coolwhite", 5))
                _set(im, rx + 1, y, rc("teal", 3 if rx < 25 else 2))

    # Horizontal steel purlin transoms
    for py in (12, 18, 23):
        _fill(im, 4, py, 44, py + 1, rc("teal", 2))
        _fill(im, 5, py, 24, py + 1, rc("coolwhite", 4))

    # 3. Crown ridge louver spine (y=4..7)
    _fill(im, 9, 5, 39, 7, rc("concrete", 1))
    _fill(im, 10, 5, 38, 6, rc("white", 6))
    _fill(im, 12, 4, 36, 5, rc("teal", 3))
    return im


def make_m068_prop_clock_pavilion_2x2() -> Image.Image:
    """32x32 Pyongyang neoclassical cream-stone & jade-roof academic clock belvedere."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded stepped cream-stone plinth & balustrade (y=26..31)
    _fill(im, 3, 29, 29, 32, rc("stone", 1))
    _fill(im, 4, 28, 28, 31, rc("cream", 4))
    _fill(im, 4, 27, 28, 28, rc("cream", 6))
    _fill(im, 5, 25, 27, 27, rc("teal", 3))

    # 2. Cream-stone clock tower body with pastel-teal corner pilasters (y=12..25)
    _fill(im, 6, 12, 26, 26, rc("stone", 1))
    _fill(im, 7, 13, 25, 25, rc("cream", 5))
    _fill(im, 7, 13, 9, 25, rc("teal", 4))   # sunlit left teal pilaster
    _fill(im, 23, 13, 25, 25, rc("teal", 2)) # shaded right teal pilaster
    _fill(im, 7, 13, 25, 14, rc("cream", 6)) # upper cornice lip

    # 3. Circular brass-rimmed architectural clock face (cx=15..16, cy=18..19)
    _fill(im, 12, 15, 20, 23, rc("yellow", 2))
    _fill(im, 13, 14, 19, 24, rc("yellow", 2))
    _fill(im, 13, 15, 19, 23, rc("white", 6))
    _fill(im, 12, 16, 20, 22, rc("white", 6))
    # Subtle brass rim highlight + navy 10:10 clock hands
    _fill(im, 13, 15, 19, 16, rc("yellow", 4))
    _set(im, 16, 19, rc("navy", 1))
    _set(im, 15, 18, rc("navy", 1))
    _set(im, 14, 17, rc("navy", 2))
    _set(im, 17, 18, rc("navy", 1))
    _set(im, 18, 17, rc("navy", 2))

    # 4. Glazed jade-green (cheonggiwa) hipped pavilion cap roof (y=4..12)
    cap_rows = [
        (12, 4, 28), (11, 5, 27), (10, 6, 26), (9, 7, 25),
        (8, 9, 23), (7, 10, 22), (6, 12, 20), (5, 13, 19), (4, 14, 18),
    ]
    for y, x0, x1 in cap_rows:
        _fill(im, x0, y, x1, y + 1, rc("midori", 1))
        if x1 - x0 > 2:
            mid = (x0 + x1) // 2
            _fill(im, x0 + 1, y, mid, y + 1, rc("midori", 5))
            _fill(im, mid, y, x1 - 1, y + 1, rc("midori", 3))
            _set(im, x0 + 1, y, rc("midori", 6))
    # Crisp whitewashed eave band & simple gilded architectural finial (y=1..4)
    _fill(im, 5, 12, 27, 13, rc("white", 6))
    _fill(im, 15, 1, 17, 4, rc("yellow", 3))
    _set(im, 15, 1, rc("yellow", 5))
    return im


def make_m068_prop_science_dome_2x2() -> Image.Image:
    """32x32 Modernist aluminum-and-glass scientific observatory dome on teal-trimmed concrete drum."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded cylindrical concrete & pastel-teal laboratory drum (y=21..31)
    _fill(im, 2, 29, 30, 32, rc("concrete", 1))
    _fill(im, 3, 21, 29, 30, rc("concrete", 2))
    _fill(im, 4, 22, 28, 29, rc("coolwhite", 4))
    _fill(im, 4, 22, 12, 29, rc("coolwhite", 5))
    _fill(im, 21, 22, 28, 29, rc("concrete", 3))
    _fill(im, 3, 21, 29, 22, rc("teal", 3))
    _fill(im, 4, 21, 18, 22, rc("teal", 5))
    # Clerestory instrumentation portholes on drum
    _fill(im, 4, 24, 28, 27, rc("steel", 2))
    for px in range(6, 27, 4):
        _fill(im, px, 25, px + 2, 26, rc("glass", 5))

    # 2. Ribbed silver-aluminum observatory hemisphere (y=4..21)
    dome_rows = [
        (4, 12, 20), (5, 10, 22), (6, 8, 24), (7, 7, 25), (8, 6, 26),
        (9, 5, 27), (10, 4, 28), (11, 4, 28), (12, 3, 29), (13, 3, 29),
        (14, 3, 29), (15, 2, 30), (16, 2, 30), (17, 2, 30), (18, 2, 30),
        (19, 2, 30), (20, 2, 30),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, rc("steel", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("coolwhite", 4))
            l_end = x0 + max(2, (x1 - x0) // 3)
            r_start = x1 - max(2, (x1 - x0) // 4)
            _fill(im, x0 + 1, y, l_end, y + 1, rc("white", 6))
            _fill(im, r_start, y, x1 - 1, y + 1, rc("steel", 4))

    # Deep glass meridian telescope shutter & teal frame seams
    _fill(im, 13, 4, 19, 21, rc("steel", 1))
    _fill(im, 14, 5, 18, 20, rc("glass", 3))
    _fill(im, 15, 6, 17, 14, rc("glass", 6))
    _fill(im, 13, 5, 14, 20, rc("teal", 4))
    _fill(im, 18, 5, 19, 20, rc("teal", 2))
    for sy in (10, 16):
        _fill(im, 4, sy, 13, sy + 1, rc("steel", 3))
        _fill(im, 19, sy, 28, sy + 1, rc("steel", 2))

    # Small scientific telemetry spire on crown (y=1..4)
    _fill(im, 15, 1, 17, 4, rc("steel", 2))
    _set(im, 15, 1, rc("coolwhite", 5))
    return im


def make_m068_sign_medical_cross_2x1() -> Image.Image:
    """32x16 Clean architectural hospital & clinic signboard with red medical cross emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Brushed steel & teal frame with 3/4 underside shadow
    _fill(im, 1, 2, 31, 15, rc("teal", 1))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 3))
    # Left bold red medical cross emblem (x=4..11, y=4..12)
    _fill(im, 4, 4, 11, 12, rc("coolwhite", 5))
    _fill(im, 7, 5, 9, 11, rc("red", 3))
    _fill(im, 5, 7, 11, 9, rc("red", 3))
    _fill(im, 7, 5, 8, 10, rc("red", 4))
    _fill(im, 5, 7, 10, 8, rc("red", 4))
    # Right strictly geometric clinical teal & blue fascia bars (no text/slogans)
    _fill(im, 13, 4, 29, 8, rc("teal", 3))
    _fill(im, 14, 5, 28, 7, rc("white", 6))
    _fill(im, 15, 5, 22, 7, rc("teal", 4))
    _fill(im, 13, 9, 29, 12, rc("blue", 3))
    _fill(im, 14, 10, 28, 11, rc("coolwhite", 5))
    return im


def make_m068_sign_school_crest_2x1() -> Image.Image:
    """32x16 Pastel-teal & cream architectural school/academy fascia plaque with open-book geometric motif."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Carved cream-stone & pastel-teal frame
    _fill(im, 1, 2, 31, 15, rc("stone", 1))
    _fill(im, 2, 3, 30, 13, rc("cream", 6))
    _fill(im, 2, 13, 30, 14, rc("stone", 4))
    # Recessed deep teal field with gold hairline top border
    _fill(im, 3, 4, 29, 12, rc("teal", 2))
    _fill(im, 3, 4, 29, 5, rc("yellow", 4))
    # Left stylized geometric open-book academic icon (x=5..12, y=6..11)
    _fill(im, 5, 6, 8, 11, rc("cream", 6))
    _fill(im, 9, 6, 12, 11, rc("cream", 5))
    _fill(im, 8, 6, 9, 11, rc("yellow", 3))  # book spine
    _set(im, 6, 8, rc("teal", 3))
    _set(im, 10, 8, rc("teal", 3))
    # Right clean geometric architectural molding bars (zero slogans/text)
    _fill(im, 14, 6, 27, 8, rc("cream", 6))
    _fill(im, 14, 9, 24, 11, rc("teal", 4))
    _fill(im, 25, 9, 27, 11, rc("yellow", 4))
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and save all 6 bespoke m068_* parts with strict validation."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in PARTS_DIR.glob("*.png"):
        old_png.unlink()
    specs = [
        ("m068_prop_rink_shell_4x2", make_m068_prop_rink_shell_4x2()),
        ("m068_prop_arena_arch_3x2", make_m068_prop_arena_arch_3x2()),
        ("m068_prop_clock_pavilion_2x2", make_m068_prop_clock_pavilion_2x2()),
        ("m068_prop_science_dome_2x2", make_m068_prop_science_dome_2x2()),
        ("m068_sign_medical_cross_2x1", make_m068_sign_medical_cross_2x1()),
        ("m068_sign_school_crest_2x1", make_m068_sign_school_crest_2x1()),
    ]
    out_ids: list[str] = []
    for pid, im in specs:
        _check_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        out_ids.append(pid)
    return out_ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers (enforcing >= 2 roof rows & clean 2-layer separation)
# ---------------------------------------------------------------------------

def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def deck_9(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"Deck {prefix} at ({x},{y}) must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "e_edge": f"{prefix}_e",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert w >= 2 and h >= 2, f"Sloped roof {prefix} must be >= 2x2 (got {w}x{h})"
    ops: list[dict[str, Any]] = []
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_ridge_l",
        "mids": [f"{prefix}_ridge_m"],
        "right": f"{prefix}_ridge_r",
    })
    for dy in range(1, h - 1):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + dy,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + h - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_block(prefix: str, x: int, y: int, w: int, h: int, *, ground_floor: bool = True) -> list[dict[str, Any]]:
    assert w >= 2 and h >= 1, f"Wall block {prefix} invalid size {w}x{h}"
    ops: list[dict[str, Any]] = []
    upper_rows = h - 1 if ground_floor else h
    for dy in range(upper_rows):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + dy,
            "w": w,
            "left": f"{prefix}_l",
            "mids": [f"{prefix}_mA", f"{prefix}_mB"],
            "right": f"{prefix}_r",
        })
    if ground_floor:
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + h - 1,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        })
    return ops


def win_row(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [st(part, x, y) for x in xs]


# ---------------------------------------------------------------------------
# 20 Distinct North Korean Schools, Universities, Hospitals & Sports Halls
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic pastel-trimmed middle/high school main block (14x8)
    b1_stamps: list[dict[str, Any]] = [
        # Symmetrical pastel-mint classroom wings (x=0..14, y=1..7, 2-row teal deck y=1..2)
        deck_9("kp_deck_teal", 0, 1, 14, 2),
        *wall_block("kp_wall_mint", 0, 3, 14, 5, ground_floor=True),
        # Raised central cream-stone entrance pavilion (x=5..9, y=0..7, 2-row cream deck y=0..1)
        deck_9("kp_deck_cream", 5, 0, 4, 2),
        *wall_block("kp_wall_cream", 5, 2, 4, 6, ground_floor=True),
        # Symmetrical classroom windows across both wings
        *win_row("kp_win_casement", [1, 3, 10, 12], 4),
        *win_row("kp_win_casement_lit", [2, 4, 9, 11], 4),
        *win_row("kp_win_casement_lit", [1, 3, 10, 12], 5),
        *win_row("kp_win_casement", [2, 4, 9, 11], 5),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], 6),
        # Central pavilion arched gallery, geometric mosaic, school crest & grand portal
        *win_row("kp_win_monument_arch", [6, 7], 3),
        st("kp_prop_mosaic_2x1", 6, 4),
        st("m068_sign_school_crest_2x1", 6, 6),
        st("kp_door_colonnade_2x1", 6, 7),
        st("kp_door_rural_1x1", 1, 7),
        st("kp_door_rural_1x1", 12, 7),
        *win_row("kp_win_casement_lit", [3, 4, 9, 10], 7),
        # Grounded clock pavilion on central cream deck + wing solar arrays
        st("m068_prop_clock_pavilion_2x2", 6, 0),
        st("kp_prop_solar_2x1", 1, 1),
        st("kp_prop_solar_2x1", 11, 1),
    ]
    buildings.append({
        "id": "m068_01_kp_pastel_middle_school",
        "nameKo": "북한 파스텔 중·고등학교 본관",
        "nameEn": "Classic Pastel-Trimmed Middle and High School Main Block",
        "category": "civic",
        "style": "kp",
        "interior": "school",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "중·고등학교 중앙 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서측 교실동 출입구"},
            {"x": 12, "y": 7, "w": 1, "h": 1, "label": "동측 교실동 출입구"},
        ],
        "tags": ["학교", "중학교", "고등학교", "파스텔", "시계탑", "school", "middle-school", "high-school", "pastel"],
        "stamps": b1_stamps,
    })

    # 2. University science & engineering tower (10x13)
    b2_stamps: list[dict[str, Any]] = [
        # Wide lower laboratory podium (x=0..10, y=5..12, 2-row teal deck y=5..6)
        deck_9("kp_deck_teal", 0, 5, 10, 2),
        *wall_block("kp_wall_mint", 0, 7, 10, 6, ground_floor=True),
        # Tall recessed central science & engineering shaft (x=2..8, y=0..12, 2-row concrete deck y=0..1)
        deck_9("kp_deck_conc", 2, 0, 6, 2),
        *wall_block("kp_wall_cream", 2, 2, 6, 11, ground_floor=True),
        # Tower upper floors: ribbon glazing & symmetrical recessed balconies
        *win_row("kp_win_ribbon", [3, 4, 5, 6], 3),
        *win_row("kp_win_balc_sym", [3, 6], 4),
        *win_row("kp_win_casement_lit", [4, 5], 4),
        *win_row("kp_win_ribbon", [3, 4, 5, 6], 5),
        *win_row("kp_win_balc_sym", [3, 6], 6),
        *win_row("kp_win_casement", [4, 5], 6),
        *win_row("kp_win_ribbon", [3, 4, 5, 6], 7),
        *win_row("kp_win_balc_sym", [3, 6], 8),
        *win_row("kp_win_casement_lit", [4, 5], 8),
        st("kp_prop_mosaic_2x1", 4, 9),
        *win_row("kp_win_monument_arch", [3, 6], 10),
        # Flanking podium lab windows
        *win_row("kp_win_ribbon", [1, 8], 8),
        *win_row("kp_win_casement_lit", [1, 8], 9),
        *win_row("kp_win_ribbon", [1, 8], 10),
        *win_row("kp_win_casement", [1, 8], 11),
        # Ground-floor crest, grand colonnade entrance & side lab access
        st("m068_sign_school_crest_2x1", 4, 11),
        st("kp_door_colonnade_2x1", 4, 12),
        st("gl_door_apt_1x1", 1, 12),
        st("gl_door_apt_1x1", 8, 12),
        # Grounded science observatory dome + telemetry antenna & podium HVAC
        st("m068_prop_science_dome_2x2", 4, 0),
        st("kp_prop_antenna", 2, 0),
        st("kp_prop_hvac", 7, 0),
        st("kp_prop_hvac", 1, 5),
        st("kp_prop_tank", 8, 5),
    ]
    buildings.append({
        "id": "m068_02_kp_univ_science_tower",
        "nameKo": "북한 대학 이공계 과학타워",
        "nameEn": "University Science and Engineering Tower",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 10,
        "height": 13,
        "doorEvents": [
            {"x": 4, "y": 12, "w": 2, "h": 1, "label": "이공계 과학타워 중앙 정문"},
            {"x": 1, "y": 12, "w": 1, "h": 1, "label": "서측 공학실험동 출입구"},
            {"x": 8, "y": 12, "w": 1, "h": 1, "label": "동측 연구동 출입구"},
        ],
        "tags": ["대학교", "이공계", "과학타워", "천문돔", "고층", "university", "science", "engineering", "tower"],
        "stamps": b2_stamps,
    })

    # 3. University stone humanities hall (14x9)
    b3_stamps: list[dict[str, Any]] = [
        # Monumental cream granite academic hall with 3-row jade-green glazed roof (y=1..3)
        *sloped_roof("kp_roof_green", 0, 1, 14, 3),
        *wall_block("kp_wall_cream", 0, 4, 14, 5, ground_floor=True),
        # Central raised stone entrance pavilion (x=5..9, y=0..8, 2-row cream deck y=0..1)
        deck_9("kp_deck_cream", 5, 0, 4, 2),
        *wall_block("kp_wall_cream", 5, 2, 4, 7, ground_floor=True),
        # Classical monumental arched windows along wings
        *win_row("kp_win_monument_arch", [1, 2, 3, 4, 9, 10, 11, 12], 5),
        *win_row("kp_win_casement_lit", [1, 3, 10, 12], 6),
        *win_row("kp_win_casement", [2, 4, 9, 11], 6),
        *win_row("kp_win_monument_arch", [1, 2, 3, 4, 9, 10, 11, 12], 7),
        # Central hall arched gallery, ceramic mosaic, civic fascia & portals
        *win_row("kp_win_monument_arch", [6, 7], 3),
        st("kp_prop_mosaic_2x1", 6, 5),
        st("kp_sign_civic_red_2x1", 6, 7),
        st("kp_door_colonnade_2x1", 6, 8),
        st("kp_door_apt_2x1", 1, 8),
        st("kp_door_apt_2x1", 11, 8),
        *win_row("kp_win_casement_lit", [4, 9], 8),
        # Grounded clock pavilion on central cream deck + brick chimneys on roof slope
        st("m068_prop_clock_pavilion_2x2", 6, 0),
        st("kp_prop_chimney", 2, 2),
        st("kp_prop_chimney", 11, 2),
    ]
    buildings.append({
        "id": "m068_03_kp_univ_humanities_hall",
        "nameKo": "북한 대학 석조 인문관",
        "nameEn": "University Stone Humanities Hall",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "인문관 중앙 열주 정문"},
            {"x": 1, "y": 8, "w": 2, "h": 1, "label": "서편 어문학부 출입구"},
            {"x": 11, "y": 8, "w": 2, "h": 1, "label": "동편 사학부 출입구"},
        ],
        "tags": ["대학교", "인문관", "석조", "청기와", "본관", "university", "humanities", "stone", "neoclassical"],
        "stamps": b3_stamps,
    })

    # 4. University central library (16x10)
    b4_stamps: list[dict[str, Any]] = [
        # Grand terraced Korean-modernist library wings with 3-row glazed jade-green roof (y=2..4)
        *sloped_roof("kp_roof_green", 0, 2, 16, 3),
        *wall_block("kp_wall_cream", 0, 5, 16, 5, ground_floor=True),
        # Elevated central multi-tier reading hall with 3-row jade-green roof (x=4..12, y=0..2)
        *sloped_roof("kp_roof_green", 4, 0, 8, 3),
        *wall_block("kp_wall_cream", 4, 3, 8, 7, ground_floor=True),
        # Tall reading-room arched & lit windows across upper and lower wings
        *win_row("kp_win_monument_arch", [5, 6, 7, 8, 9, 10], 4),
        *win_row("kp_win_casement_lit", [5, 7, 8, 10], 5),
        *win_row("kp_win_monument_arch", [6, 9], 5),
        *win_row("kp_win_monument_arch", [1, 2, 3, 12, 13, 14], 6),
        *win_row("kp_win_casement_lit", [1, 3, 5, 10, 12, 14], 7),
        *win_row("kp_win_monument_arch", [2, 6, 9, 13], 7),
        st("kp_prop_mosaic_2x1", 7, 7),
        *win_row("kp_win_ribbon", [1, 2, 3, 12, 13, 14], 8),
        # Grand central library entrance, crest & flanking reading-room doors
        st("m068_sign_school_crest_2x1", 7, 8),
        st("kp_door_colonnade_2x1", 7, 9),
        st("kp_door_colonnade_2x1", 1, 9),
        st("kp_door_colonnade_2x1", 13, 9),
        *win_row("kp_win_casement_lit", [5, 10], 9),
        # Grounded skylights on solid jade-green roof slope rows
        st("gl_prop_skylight_2x1", 7, 1),
        st("gl_prop_skylight_2x1", 1, 3),
        st("gl_prop_skylight_2x1", 13, 3),
    ]
    buildings.append({
        "id": "m068_04_kp_univ_central_library",
        "nameKo": "북한 대학 중앙도서관",
        "nameEn": "University Central Library",
        "category": "civic",
        "style": "kp",
        "interior": "library",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 7, "y": 9, "w": 2, "h": 1, "label": "중앙도서관 대현관"},
            {"x": 1, "y": 9, "w": 2, "h": 1, "label": "서편 열람실 입구"},
            {"x": 13, "y": 9, "w": 2, "h": 1, "label": "동편 장서각 입구"},
        ],
        "tags": ["도서관", "중앙도서관", "대학교", "청기와", "열람실", "library", "university", "study-hall"],
        "stamps": b4_stamps,
    })

    # 5. Student dormitory slab (12x11)
    b5_stamps: list[dict[str, Any]] = [
        # Pastel salmon-coral Pyongyang precast residential dorm slab (2-row concrete deck y=0..1)
        deck_9("kp_deck_conc", 0, 0, 12, 2),
        *wall_block("kp_wall_coral", 0, 2, 12, 9, ground_floor=True),
        # 7 floors of rhythmic student rooms & symmetrical recessed balconies
        *win_row("kp_win_balc_sym", [1, 4, 7, 10], 3),
        *win_row("kp_win_casement", [2, 5, 8], 3),
        *win_row("kp_win_casement_lit", [3, 6, 9], 3),
        *win_row("kp_win_casement_lit", [1, 3, 6, 8, 10], 4),
        *win_row("kp_win_casement", [2, 4, 5, 7, 9], 4),
        *win_row("kp_win_balc_sym", [1, 4, 7, 10], 5),
        *win_row("kp_win_casement_lit", [2, 6, 9], 5),
        *win_row("kp_win_casement", [3, 5, 8], 5),
        *win_row("kp_win_casement", [1, 4, 6, 9], 6),
        *win_row("kp_win_casement_lit", [2, 3, 5, 7, 8, 10], 6),
        *win_row("kp_win_balc_sym", [1, 4, 7, 10], 7),
        *win_row("kp_win_casement", [2, 5, 8, 9], 7),
        *win_row("kp_win_casement_lit", [3, 6], 7),
        *win_row("kp_win_casement_lit", [1, 4, 7, 10], 8),
        *win_row("kp_win_casement", [2, 3, 5, 6, 8, 9], 8),
        # Ground-floor canopy, student lounge windows & triple stair entrances
        st("kp_awning_teal_2x1", 5, 9),
        st("kp_door_apt_2x1", 5, 10),
        st("kp_door_apt_2x1", 1, 10),
        st("kp_door_apt_2x1", 9, 10),
        *win_row("kp_win_casement_lit", [3, 4, 7, 8], 10),
        # Grounded rooftop mechanical penthouse, solar panels, water tank & HVAC
        st("kp_prop_penthouse_2x2", 5, 0),
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_solar_2x1", 9, 0),
        st("kp_prop_tank", 3, 0),
        st("kp_prop_hvac", 8, 0),
    ]
    buildings.append({
        "id": "m068_05_kp_student_dorm_slab",
        "nameKo": "북한 대학 학생 기숙사동",
        "nameEn": "Student Dormitory Slab",
        "category": "residential",
        "style": "kp",
        "interior": "apartment",
        "width": 12,
        "height": 11,
        "doorEvents": [
            {"x": 5, "y": 10, "w": 2, "h": 1, "label": "기숙사 중앙 현관"},
            {"x": 1, "y": 10, "w": 2, "h": 1, "label": "1호 계단실 출입구"},
            {"x": 9, "y": 10, "w": 2, "h": 1, "label": "2호 계단실 출입구"},
        ],
        "tags": ["기숙사", "학생기숙사", "대학교", "파스텔", "판상형", "dormitory", "student-housing", "slab", "pastel"],
        "stamps": b5_stamps,
    })

    # 6. Kindergarten & nursery pastel house (9x7)
    b6_stamps: list[dict[str, Any]] = [
        # Bright 3-row glazed jade-green roof over two-tone coral & mint pastel nursery walls
        *sloped_roof("kp_roof_green", 0, 0, 9, 3),
        *wall_block("kp_wall_coral", 0, 3, 9, 2, ground_floor=False),
        *wall_block("kp_wall_mint", 0, 5, 9, 2, ground_floor=True),
        # Warm lit playroom windows & playful geometric mosaic band
        *win_row("kp_win_casement_lit", [1, 2, 6, 7], 3),
        st("kp_prop_mosaic_2x1", 3, 3),
        *win_row("kp_win_casement_lit", [1, 2, 6, 7], 4),
        # Striped red-cream awning + welcoming nursery doors & wide playroom window
        st("kp_awning_red_2x1", 4, 5),
        st("kp_door_shop_2x1", 4, 6),
        st("kp_win_shop_2x1", 1, 6),
        st("kp_door_rural_1x1", 7, 6),
        # Grounded chimney & solar hot-water array on solid slope row
        st("kp_prop_chimney", 1, 1),
        st("kp_prop_solar_2x1", 5, 1),
    ]
    buildings.append({
        "id": "m068_06_kp_kindergarten_nursery",
        "nameKo": "북한 파스텔 유치원·탁아소",
        "nameEn": "Kindergarten and Nursery Pastel House",
        "category": "civic",
        "style": "kp",
        "interior": "school",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1, "label": "유치원 중앙 현관"},
            {"x": 7, "y": 6, "w": 1, "h": 1, "label": "탁아소 보조 출입구"},
        ],
        "tags": ["유치원", "탁아소", "보육원", "파스텔", "학교", "kindergarten", "nursery", "daycare", "pastel"],
        "stamps": b6_stamps,
    })

    # 7. Foreign languages college (12x9)
    b7_stamps: list[dict[str, Any]] = [
        # Left bright civic-white language lab wing (x=0..8, y=1..8, 2-row teal deck y=1..2)
        deck_9("kp_deck_teal", 0, 1, 8, 2),
        *wall_block("gl_wall_civic_white", 0, 3, 8, 6, ground_floor=True),
        # Right elevated pastel-mint lecture & interpretation tower (x=7..12, y=0..8, 2-row cream deck y=0..1)
        deck_9("kp_deck_cream", 7, 0, 5, 2),
        *wall_block("kp_wall_mint", 7, 2, 5, 7, ground_floor=True),
        # Language lab continuous ribbon windows + lecture tower casements
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 5, 6], 4),
        *win_row("kp_win_casement_lit", [1, 3, 5], 5),
        *win_row("kp_win_ribbon", [2, 4, 6], 5),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 5, 6], 6),
        *win_row("kp_win_monument_arch", [8, 9, 10], 3),
        *win_row("kp_win_balc_sym", [8, 10], 5),
        st("kp_win_casement_lit", 9, 5),
        *win_row("kp_win_ribbon", [8, 9, 10], 6),
        # Ground-floor school crest, grand portal & audio-lab entrance
        st("m068_sign_school_crest_2x1", 3, 7),
        st("kp_door_colonnade_2x1", 3, 8),
        st("kp_win_shop_2x1", 1, 8),
        st("kp_door_apt_2x1", 8, 8),
        # Grounded clock pavilion on right tower + broadcast satellite dish & solar array on left deck
        st("m068_prop_clock_pavilion_2x2", 8, 0),
        st("gl_prop_sat_dish", 1, 1),
        st("kp_prop_solar_2x1", 3, 1),
        st("kp_prop_hvac", 6, 1),
    ]
    buildings.append({
        "id": "m068_07_kp_foreign_lang_college",
        "nameKo": "북한 외국어대학 본관",
        "nameEn": "Foreign Languages College",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 1, "label": "외국어대학 본관 정문"},
            {"x": 8, "y": 8, "w": 2, "h": 1, "label": "어학실습관 출입구"},
        ],
        "tags": ["외국어대학", "대학교", "어학관", "강의동", "foreign-languages", "college", "university", "academic"],
        "stamps": b7_stamps,
    })

    # 8. Medical university annex (11x9)
    b8_stamps: list[dict[str, Any]] = [
        # Clean modernist white upper clinical lecture floors & cream granite lower base (2-row teal deck y=0..1)
        deck_9("kp_deck_teal", 0, 0, 11, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 11, 5, ground_floor=False),
        *wall_block("kp_wall_cream", 0, 7, 11, 2, ground_floor=True),
        # Bright daylight laboratory ribbons & teaching theater casements
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 6, 7, 8, 9], 3),
        st("kp_win_monument_arch", 5, 3),
        *win_row("kp_win_casement_lit", [1, 3, 5, 7, 9], 4),
        *win_row("kp_win_ribbon", [2, 4, 6, 8], 4),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 6, 7, 8, 9], 5),
        st("kp_win_monument_arch", 5, 5),
        *win_row("kp_win_casement_lit", [1, 2, 8, 9], 6),
        st("kp_prop_mosaic_2x1", 4, 6),
        # Clinical signboard, teaching lobby entrance & side lab access
        st("m068_sign_medical_cross_2x1", 4, 7),
        st("kp_door_shop_2x1", 4, 8),
        st("kp_win_shop_2x1", 1, 8),
        st("gl_door_apt_1x1", 9, 8),
        *win_row("kp_win_casement_lit", [7], 8),
        # Grounded elevator penthouse, chiller cooling tower, lab skylight & HVAC
        st("kp_prop_penthouse_2x2", 1, 0),
        st("gl_prop_cooling_tower_2x2", 8, 0),
        st("gl_prop_skylight_2x1", 4, 0),
        st("kp_prop_hvac", 6, 0),
    ]
    buildings.append({
        "id": "m068_08_kp_medical_univ_annex",
        "nameKo": "북한 의과대학 연구별관",
        "nameEn": "Medical University Annex",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1, "label": "의과대학 별관 정문"},
            {"x": 9, "y": 8, "w": 1, "h": 1, "label": "임상실험실 출입구"},
        ],
        "tags": ["의과대학", "의대", "연구별관", "병원", "대학교", "medical-university", "annex", "clinical", "lab"],
        "stamps": b8_stamps,
    })

    # 9. General people's hospital with helipad (16x11)
    b9_stamps: list[dict[str, Any]] = [
        # Wide clinical ward wings (x=0..16, y=2..10, 2-row teal deck y=2..3)
        deck_9("kp_deck_teal", 0, 2, 16, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 16, 7, ground_floor=True),
        # Central raised surgical & helipad tower (x=5..11, y=0..10, 3-row solid concrete deck y=0..2 for 3x3 helipad)
        deck_9("kp_deck_conc", 5, 0, 6, 3),
        *wall_block("kp_wall_mint", 5, 3, 6, 8, ground_floor=True),
        # Patient ward balconies & surgical ribbon windows
        *win_row("kp_win_ribbon", [6, 7, 8, 9], 4),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 11, 12, 13, 14], 5),
        *win_row("kp_win_balc_sym", [6, 9], 5),
        *win_row("kp_win_casement_lit", [7, 8], 5),
        *win_row("kp_win_balc_sym", [1, 3, 12, 14], 6),
        *win_row("kp_win_casement_lit", [2, 4, 11, 13], 6),
        *win_row("kp_win_ribbon", [6, 7, 8, 9], 6),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 11, 12, 13, 14], 7),
        *win_row("kp_win_balc_sym", [6, 9], 7),
        *win_row("kp_win_casement_lit", [7, 8], 7),
        *win_row("kp_win_casement_lit", [1, 3, 12, 14], 8),
        *win_row("kp_win_ribbon", [2, 4, 6, 7, 8, 9, 11, 13], 8),
        # Medical cross signage, ambulance emergency bay, main hospital lobby & outpatient entry
        st("m068_sign_medical_cross_2x1", 7, 9),
        st("gl_sign_hospital_1x1", 2, 9),
        st("gl_door_terminal_2x1", 7, 10),
        st("gl_door_loading_2x1", 1, 10),
        st("kp_door_shop_2x1", 13, 10),
        *win_row("kp_win_casement_lit", [4, 11], 10),
        # Grounded 3x3 helipad on 6x3 central concrete deck + wing chillers & mechanical penthouse
        st("gl_prop_helipad_3x3", 6, 0),
        st("kp_prop_antenna", 5, 0),
        st("kp_prop_hvac", 10, 0),
        st("gl_prop_cooling_tower_2x2", 1, 2),
        st("kp_prop_penthouse_2x2", 13, 2),
    ]
    buildings.append({
        "id": "m068_09_kp_general_peoples_hospital",
        "nameKo": "북한 인민종합병원(헬기장)",
        "nameEn": "General Peoples Hospital with Helipad",
        "category": "civic",
        "style": "kp",
        "interior": "hospital",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 7, "y": 10, "w": 2, "h": 1, "label": "종합병원 중앙 로비"},
            {"x": 1, "y": 10, "w": 2, "h": 1, "label": "응급실 구급차 반입구"},
            {"x": 13, "y": 10, "w": 2, "h": 1, "label": "외래진료동 출입구"},
        ],
        "tags": ["종합병원", "인민병원", "병원", "헬기장", "응급실", "hospital", "helipad", "general-hospital", "emergency"],
        "stamps": b9_stamps,
    })

    # 10. Maternity & pediatric hospital (14x10)
    b10_stamps: list[dict[str, Any]] = [
        # Warm pastel-coral maternity & nursery wings (x=0..14, y=1..9, 2-row cream deck y=1..2)
        deck_9("kp_deck_cream", 0, 1, 14, 2),
        *wall_block("kp_wall_coral", 0, 3, 14, 7, ground_floor=True),
        # Central elevated cream stone pediatric atrium (x=4..10, y=0..9, 2-row teal deck y=0..1)
        deck_9("kp_deck_teal", 4, 0, 6, 2),
        *wall_block("kp_wall_cream", 4, 2, 6, 8, ground_floor=True),
        # Sunlit nursery balconies & pastel ward windows
        *win_row("kp_win_monument_arch", [5, 6, 7, 8], 3),
        *win_row("kp_win_balc_sym", [1, 3, 10, 12], 4),
        *win_row("kp_win_casement_lit", [2, 5, 8, 11], 4),
        *win_row("kp_win_ribbon", [6, 7], 4),
        *win_row("kp_win_casement_lit", [1, 2, 3, 10, 11, 12], 5),
        st("kp_prop_mosaic_2x1", 6, 5),
        *win_row("kp_win_balc_sym", [1, 3, 5, 8, 10, 12], 6),
        *win_row("kp_win_casement_lit", [2, 6, 7, 11], 6),
        *win_row("kp_win_ribbon", [1, 2, 3, 5, 6, 7, 8, 10, 11, 12], 7),
        # Medical signage, pastel canopy, grand maternity portal & pediatric clinic entry
        st("m068_sign_medical_cross_2x1", 6, 8),
        st("kp_awning_teal_2x1", 1, 8),
        st("kp_door_colonnade_2x1", 6, 9),
        st("kp_door_shop_2x1", 1, 9),
        st("kp_door_apt_2x1", 11, 9),
        # Grounded rooftop skylights, solar hot-water panels, tank & HVAC
        st("gl_prop_skylight_2x1", 6, 0),
        st("kp_prop_tank", 4, 0),
        st("kp_prop_hvac", 9, 0),
        st("kp_prop_solar_2x1", 1, 1),
        st("kp_prop_solar_2x1", 11, 1),
    ]
    buildings.append({
        "id": "m068_10_kp_maternity_pediatric_hosp",
        "nameKo": "북한 산원·아동병원",
        "nameEn": "Maternity and Pediatric Hospital",
        "category": "civic",
        "style": "kp",
        "interior": "hospital",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 6, "y": 9, "w": 2, "h": 1, "label": "산원 중앙 정문"},
            {"x": 1, "y": 9, "w": 2, "h": 1, "label": "소아과 외래 출입구"},
            {"x": 11, "y": 9, "w": 2, "h": 1, "label": "입원병동 출입구"},
        ],
        "tags": ["산원", "산부인과", "아동병원", "병원", "파스텔", "maternity", "pediatric", "hospital", "pastel"],
        "stamps": b10_stamps,
    })

    # 11. Traditional Koryo medicine clinic (10x8)
    b11_stamps: list[dict[str, Any]] = [
        # Traditional Korean charcoal giwa tiled roof (3 rows y=0..2) over cream stone walls
        *sloped_roof("kp_roof_giwa", 0, 0, 10, 3),
        *wall_block("kp_wall_cream", 0, 3, 10, 5, ground_floor=True),
        # Traditional arched & warm-lit clinic treatment windows + ceramic mosaic frieze
        *win_row("kp_win_monument_arch", [1, 2, 7, 8], 4),
        st("kp_prop_mosaic_2x1", 4, 4),
        *win_row("kp_win_casement_lit", [1, 3, 6, 8], 5),
        *win_row("kp_win_casement", [2, 4, 5, 7], 5),
        # Koryo medical signboard, apothecary display bay & colonnade entrance
        st("m068_sign_medical_cross_2x1", 4, 6),
        st("kp_door_colonnade_2x1", 4, 7),
        st("kp_win_shop_2x1", 1, 7),
        st("kp_door_rural_1x1", 8, 7),
        # Grounded herbal decoction chimneys on solid giwa roof slope row
        st("kp_prop_chimney", 2, 1),
        st("kp_prop_chimney", 7, 1),
    ]
    buildings.append({
        "id": "m068_11_kp_koryo_medicine_clinic",
        "nameKo": "북한 고려의학 진료소",
        "nameEn": "Traditional Koryo Medicine Clinic",
        "category": "civic",
        "style": "kp",
        "interior": "clinic",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1, "label": "고려의학 진료소 정문"},
            {"x": 8, "y": 7, "w": 1, "h": 1, "label": "약재실 출입구"},
        ],
        "tags": ["고려의학", "한의원", "진료소", "기와", "전통건축", "koryo-medicine", "clinic", "herbal", "traditional"],
        "stamps": b11_stamps,
    })

    # 12. County public clinic (6x6)
    b12_stamps: list[dict[str, Any]] = [
        # Compact provincial whitewashed county clinic with 2-row corrugated slate roof (y=0..1)
        *sloped_roof("kp_roof_slate", 0, 0, 6, 2),
        *wall_block("kp_wall_rural", 0, 2, 6, 4, ground_floor=True),
        # Bright exam-room windows & compact medical cross fascia
        *win_row("kp_win_casement", [1, 4], 3),
        *win_row("kp_win_casement_lit", [2, 3], 3),
        st("m068_sign_medical_cross_2x1", 2, 4),
        st("kp_door_shop_2x1", 2, 5),
        st("kp_win_casement_lit", 1, 5),
        st("kp_win_casement", 4, 5),
        # Grounded brick heating chimney on solid middle eave cell (y=1)
        st("kp_prop_chimney", 1, 1),
    ]
    buildings.append({
        "id": "m068_12_kp_county_public_clinic",
        "nameKo": "북한 군 인민진료소",
        "nameEn": "County Public Clinic",
        "category": "civic",
        "style": "kp",
        "interior": "clinic",
        "width": 6,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1, "label": "군 진료소 현관"},
        ],
        "tags": ["진료소", "보건소", "군병원", "지방", "의원", "county-clinic", "public-clinic", "health-center", "rural"],
        "stamps": b12_stamps,
    })

    # 13. Dental & eye institute (10x9)
    b13_stamps: list[dict[str, Any]] = [
        # Modern glazed curtain-wall upper specialist floors & pastel-mint podium (2-row teal deck y=0..1)
        deck_9("kp_deck_teal", 0, 0, 10, 2),
        *wall_block("gl_wall_glass_dubai", 0, 2, 10, 4, ground_floor=False),
        *wall_block("kp_wall_mint", 0, 6, 10, 3, ground_floor=True),
        # Crisp specialist clinic daylight ribbons & lit consultation rooms
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3),
        *win_row("kp_win_casement_lit", [1, 3, 6, 8], 4),
        *win_row("gl_win_ribbon", [2, 4, 5, 7], 4),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 6),
        # Specialist medical signage, wide optical showroom glazing & main entrance
        st("m068_sign_medical_cross_2x1", 4, 7),
        st("gl_sign_hospital_1x1", 1, 7),
        st("kp_door_shop_2x1", 4, 8),
        st("kp_win_shop_2x1", 1, 8),
        st("kp_win_shop_2x1", 7, 8),
        # Grounded rooftop penthouse & twin solar panels
        st("kp_prop_penthouse_2x2", 4, 0),
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_solar_2x1", 7, 0),
    ]
    buildings.append({
        "id": "m068_13_kp_dental_eye_institute",
        "nameKo": "북한 구강·안과 전문병원",
        "nameEn": "Dental and Eye Institute",
        "category": "civic",
        "style": "kp",
        "interior": "hospital",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1, "label": "구강·안과 전문병원 정문"},
        ],
        "tags": ["구강병원", "치과", "안과", "전문병원", "병원", "dental", "eye-institute", "ophthalmology", "clinic"],
        "stamps": b13_stamps,
    })

    # 14. Indoor ice-skating rink pavilion (14x8)
    b14_stamps: list[dict[str, Any]] = [
        # Wide modernist civic-white concourse podium (x=0..14, y=2..7, 2-row teal deck y=2..3)
        deck_9("kp_deck_teal", 0, 2, 14, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 14, 4, ground_floor=True),
        # Elevated central cream arena drum (x=3..11, y=0..7, 2-row cream deck y=0..1) crowned by pleated shell
        deck_9("kp_deck_cream", 3, 0, 8, 2),
        *wall_block("kp_wall_cream", 3, 2, 8, 6, ground_floor=True),
        # High clerestory glazing around central arena drum & wide concourse windows
        *win_row("kp_win_ribbon", [4, 5, 6, 7, 8, 9], 3),
        *win_row("kp_win_ribbon", [4, 5, 6, 7, 8, 9], 5),
        *win_row("kp_win_casement_lit", [1, 2, 11, 12], 5),
        st("m068_sign_school_crest_2x1", 6, 6),
        st("gl_door_terminal_2x1", 6, 7),
        st("kp_door_shop_2x1", 1, 7),
        st("kp_door_shop_2x1", 11, 7),
        *win_row("kp_win_casement_lit", [4, 9], 7),
        # Iconic grounded pleated ice-rink shell vault + ice-plant refrigeration chillers
        st("m068_prop_rink_shell_4x2", 5, 0),
        st("kp_prop_hvac", 3, 0),
        st("kp_prop_hvac", 10, 0),
        st("gl_prop_cooling_tower_2x2", 1, 2),
        st("gl_prop_cooling_tower_2x2", 11, 2),
    ]
    buildings.append({
        "id": "m068_14_kp_ice_skating_rink",
        "nameKo": "북한 평양 빙상관",
        "nameEn": "Indoor Ice-Skating Rink Pavilion",
        "category": "civic",
        "style": "kp",
        "interior": "gym",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "빙상관 중앙 로비"},
            {"x": 1, "y": 7, "w": 2, "h": 1, "label": "서편 관중석 출입구"},
            {"x": 11, "y": 7, "w": 2, "h": 1, "label": "동편 선수 출입구"},
        ],
        "tags": ["빙상관", "아이스링크", "스케이트장", "체육관", "파빌리온", "ice-rink", "skating", "arena", "sports"],
        "stamps": b14_stamps,
    })

    # 15. Municipal indoor gymnasium (14x9)
    b15_stamps: list[dict[str, Any]] = [
        # Monumental concrete-steel roofed municipal arena (2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 0, 0, 14, 2),
        *wall_block("kp_wall_mint", 0, 2, 14, 3, ground_floor=False),
        *wall_block("kp_wall_cream", 0, 5, 14, 4, ground_floor=True),
        # High stadium clerestory glazing bays & monumental lower concourse arches
        st("gl_win_factory_2x1", 1, 3),
        st("gl_win_factory_2x1", 4, 3),
        st("gl_win_factory_2x1", 8, 3),
        st("gl_win_factory_2x1", 11, 3),
        *win_row("kp_win_monument_arch", [1, 2, 3, 4, 9, 10, 11, 12], 5),
        st("kp_prop_mosaic_2x1", 6, 5),
        *win_row("kp_win_casement_lit", [1, 3, 5, 8, 10, 12], 6),
        *win_row("kp_win_ribbon", [2, 4, 9, 11], 6),
        # Civic red-gold architectural fascia & triple spectator portals
        st("kp_sign_civic_red_2x1", 6, 7),
        st("kp_door_colonnade_2x1", 6, 8),
        st("kp_door_shop_2x1", 2, 8),
        st("kp_door_shop_2x1", 10, 8),
        # Twin grounded arched arena skylight vaults flanking central mechanical penthouse
        st("m068_prop_arena_arch_3x2", 2, 0),
        st("m068_prop_arena_arch_3x2", 9, 0),
        st("kp_prop_penthouse_2x2", 6, 0),
    ]
    buildings.append({
        "id": "m068_15_kp_municipal_gymnasium",
        "nameKo": "북한 시립 실내체육관",
        "nameEn": "Municipal Indoor Gymnasium",
        "category": "civic",
        "style": "kp",
        "interior": "gym",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "실내체육관 중앙 정문"},
            {"x": 2, "y": 8, "w": 2, "h": 1, "label": "서편 관중 출입구"},
            {"x": 10, "y": 8, "w": 2, "h": 1, "label": "동편 관중 출입구"},
        ],
        "tags": ["실내체육관", "체육관", "경기장", "시립체육관", "gymnasium", "indoor-arena", "sports-hall", "municipal"],
        "stamps": b15_stamps,
    })

    # 16. Table-tennis & wrestling sports hall (11x8)
    b16_stamps: list[dict[str, Any]] = [
        # Pastel-coral upper training hall over concrete-panel lower service podium (2-row concrete deck y=0..1)
        deck_9("kp_deck_conc", 0, 0, 11, 2),
        *wall_block("kp_wall_coral", 0, 2, 11, 4, ground_floor=False),
        *wall_block("kp_wall_panel", 0, 6, 11, 2, ground_floor=True),
        # Wide clerestory court windows & bright training-room ribbons
        st("gl_win_factory_2x1", 1, 3),
        st("gl_win_factory_2x1", 4, 3),
        st("gl_win_factory_2x1", 8, 3),
        *win_row("kp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], 4),
        *win_row("kp_win_casement_lit", [1, 3, 5, 7, 9], 5),
        # Red-cream striped entrance awning, sports hall lobby & equipment loading bay
        st("kp_awning_red_2x1", 4, 6),
        st("kp_door_shop_2x1", 4, 7),
        st("gl_door_loading_2x1", 1, 7),
        st("kp_win_shop_2x1", 8, 7),
        # Grounded central arched skylight vault + flanking solar arrays
        st("m068_prop_arena_arch_3x2", 4, 0),
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_solar_2x1", 8, 0),
    ]
    buildings.append({
        "id": "m068_16_kp_tabletennis_wrestling_hall",
        "nameKo": "북한 탁구·레슬링 체육관",
        "nameEn": "Table-Tennis and Wrestling Sports Hall",
        "category": "civic",
        "style": "kp",
        "interior": "gym",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1, "label": "탁구·레슬링관 정문"},
            {"x": 1, "y": 7, "w": 2, "h": 1, "label": "장비 반입 출입구"},
        ],
        "tags": ["탁구장", "레슬링관", "체육관", "스포츠홀", "훈련장", "table-tennis", "wrestling", "sports-hall", "gym"],
        "stamps": b16_stamps,
    })

    # 17. Indoor swimming complex (15x8)
    b17_stamps: list[dict[str, Any]] = [
        # Luminous glass & pastel-mint natatorium complex (2-row teal deck y=0..1)
        deck_9("kp_deck_teal", 0, 0, 15, 2),
        *wall_block("gl_wall_glass_dubai", 0, 2, 15, 3, ground_floor=False),
        *wall_block("kp_wall_mint", 0, 5, 15, 3, ground_floor=True),
        # Panoramic pool-hall glazing & sunlit viewing concourse
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], 3),
        st("gl_win_shop_2x1", 1, 5),
        st("gl_win_shop_2x1", 4, 5),
        st("kp_prop_mosaic_2x1", 6, 5),
        st("gl_win_shop_2x1", 9, 5),
        st("gl_win_shop_2x1", 12, 5),
        # Teal-white canopy, main natatorium glass terminal doors & locker-wing entrances
        st("kp_awning_teal_2x1", 6, 6),
        st("gl_door_terminal_2x1", 6, 7),
        st("kp_door_shop_2x1", 2, 7),
        st("kp_door_shop_2x1", 11, 7),
        *win_row("kp_win_casement_lit", [5, 9], 7),
        # Grounded central natatorium arch skylight + twin skylights & humidity HVAC units
        st("m068_prop_arena_arch_3x2", 6, 0),
        st("gl_prop_skylight_2x1", 3, 0),
        st("gl_prop_skylight_2x1", 10, 0),
        st("kp_prop_hvac", 1, 0),
        st("kp_prop_hvac", 13, 0),
    ]
    buildings.append({
        "id": "m068_17_kp_indoor_swimming_complex",
        "nameKo": "북한 실내수영관",
        "nameEn": "Indoor Swimming Complex",
        "category": "civic",
        "style": "kp",
        "interior": "gym",
        "width": 15,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "실내수영관 중앙 정문"},
            {"x": 2, "y": 7, "w": 2, "h": 1, "label": "서편 수영장 출입구"},
            {"x": 11, "y": 7, "w": 2, "h": 1, "label": "동편 다이빙풀 출입구"},
        ],
        "tags": ["실내수영관", "수영장", "물놀이장", "체육관", "파스텔", "swimming", "natatorium", "pool", "aquatic"],
        "stamps": b17_stamps,
    })

    # 18. Agricultural college hall (12x8)
    b18_stamps: list[dict[str, Any]] = [
        # Dignified cream-stone agricultural college with 3-row glazed jade-green roof (y=0..2)
        *sloped_roof("kp_roof_green", 0, 0, 12, 3),
        *wall_block("kp_wall_cream", 0, 3, 12, 5, ground_floor=True),
        # Agronomy lab windows, classical arches & geometric ceramic frieze
        *win_row("kp_win_monument_arch", [1, 2, 3, 8, 9, 10], 4),
        st("kp_prop_mosaic_2x1", 5, 4),
        *win_row("kp_win_casement_lit", [1, 3, 5, 6, 8, 10], 5),
        *win_row("kp_win_casement", [2, 4, 7, 9], 5),
        *win_row("kp_win_ribbon", [1, 2, 3, 8, 9, 10], 6),
        # Academic crest, central colonnade portal & flanking botany-wing doors
        st("m068_sign_school_crest_2x1", 5, 6),
        st("kp_door_colonnade_2x1", 5, 7),
        st("kp_door_rural_1x1", 1, 7),
        st("kp_door_rural_1x1", 10, 7),
        *win_row("kp_win_casement_lit", [3, 8], 7),
        # Grounded greenhouse skylight & twin solar panels on solid jade-green slope row
        st("gl_prop_skylight_2x1", 5, 1),
        st("kp_prop_solar_2x1", 2, 1),
        st("kp_prop_solar_2x1", 8, 1),
    ]
    buildings.append({
        "id": "m068_18_kp_agricultural_college",
        "nameKo": "북한 농업대학 본관",
        "nameEn": "Agricultural College Hall",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "농업대학 본관 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 농학실험실 출입구"},
            {"x": 10, "y": 7, "w": 1, "h": 1, "label": "동편 식물표본실 출입구"},
        ],
        "tags": ["농업대학", "농대", "대학교", "청기와", "연구관", "agricultural-college", "agronomy", "university"],
        "stamps": b18_stamps,
    })

    # 19. Academy of sciences lab building (13x11)
    b19_stamps: list[dict[str, Any]] = [
        # Main concrete-panel research institute slab (x=0..13, y=2..10, 2-row concrete deck y=2..3)
        deck_9("kp_deck_conc", 0, 2, 13, 2),
        *wall_block("kp_wall_panel", 0, 4, 13, 7, ground_floor=True),
        # Raised left civic-white cleanroom & observatory wing (x=0..6, y=0..10, 2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 0, 0, 6, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 6, 9, ground_floor=True),
        # Left cleanroom tower glazing
        *win_row("kp_win_ribbon", [1, 2, 3, 4], 3),
        *win_row("kp_win_casement_lit", [1, 3], 4),
        *win_row("kp_win_ribbon", [2, 4], 4),
        *win_row("kp_win_ribbon", [1, 2, 3, 4], 5),
        st("gl_win_factory_2x1", 1, 7),
        st("gl_win_factory_2x1", 3, 7),
        # Right heavy apparatus & laboratory floors
        *win_row("kp_win_ribbon", [7, 8, 9, 10, 11], 5),
        st("gl_win_factory_2x1", 7, 6),
        st("gl_win_factory_2x1", 10, 6),
        *win_row("kp_win_casement_lit", [7, 9, 11], 7),
        *win_row("kp_win_ribbon", [8, 10], 7),
        *win_row("kp_win_ribbon", [7, 8, 9, 10, 11], 8),
        # Blue-white technical fascia, main institute portal & apparatus loading bay
        st("kp_sign_shop_blue_2x1", 8, 9),
        st("gl_door_civic_2x1", 8, 10),
        st("gl_door_loading_2x1", 2, 10),
        *win_row("kp_win_casement_lit", [6, 11], 10),
        # Grounded scientific dome + telemetry dish/antenna on left tower + chiller & solar on right deck
        st("m068_prop_science_dome_2x2", 2, 0),
        st("kp_prop_antenna", 1, 0),
        st("gl_prop_sat_dish", 4, 0),
        st("gl_prop_cooling_tower_2x2", 7, 2),
        st("kp_prop_solar_2x1", 10, 2),
    ]
    buildings.append({
        "id": "m068_19_kp_academy_of_sciences_lab",
        "nameKo": "북한 과학원 연구동",
        "nameEn": "Academy of Sciences Lab Building",
        "category": "civic",
        "style": "kp",
        "interior": "university",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 8, "y": 10, "w": 2, "h": 1, "label": "과학원 연구동 정문"},
            {"x": 2, "y": 10, "w": 2, "h": 1, "label": "연구장비 반입구"},
        ],
        "tags": ["과학원", "연구소", "실험동", "천문돔", "클린룸", "academy-of-sciences", "research-lab", "science"],
        "stamps": b19_stamps,
    })

    # 20. Flagship national medical center (16x13)
    b20_stamps: list[dict[str, Any]] = [
        # Wide outpatient & diagnostic granite podium (x=0..16, y=4..12, 2-row teal deck y=4..5)
        deck_9("kp_deck_teal", 0, 4, 16, 2),
        *wall_block("kp_wall_cream", 0, 6, 16, 7, ground_floor=True),
        # Towering central national inpatient & surgical core (x=3..13, y=0..12, 3-row solid concrete deck y=0..2)
        deck_9("kp_deck_conc", 3, 0, 10, 3),
        *wall_block("gl_wall_civic_white", 3, 3, 10, 7, ground_floor=False),
        *wall_block("kp_wall_mint", 3, 10, 10, 3, ground_floor=True),
        # Upper inpatient ward floors (y=4..9) with balconies & clinical ribbon glazing
        *win_row("kp_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 4),
        *win_row("kp_win_balc_sym", [4, 6, 9, 11], 5),
        *win_row("kp_win_casement_lit", [5, 7, 8, 10], 5),
        *win_row("kp_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 6),
        *win_row("kp_win_balc_sym", [4, 6, 9, 11], 7),
        *win_row("kp_win_casement_lit", [5, 7, 8, 10], 7),
        *win_row("kp_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 8),
        *win_row("kp_win_monument_arch", [4, 5, 10, 11], 9),
        st("kp_prop_mosaic_2x1", 7, 9),
        # Flanking diagnostic podium windows
        *win_row("kp_win_ribbon", [1, 2, 13, 14], 7),
        *win_row("kp_win_casement_lit", [1, 14], 8),
        *win_row("kp_win_ribbon", [2, 13], 8),
        *win_row("kp_win_monument_arch", [1, 2, 13, 14], 9),
        *win_row("kp_win_ribbon", [1, 2, 4, 5, 10, 11, 13, 14], 10),
        # Flagship medical cross plaques, grand colonnade portal, emergency bay & outpatient wing
        st("m068_sign_medical_cross_2x1", 7, 11),
        st("gl_sign_hospital_1x1", 1, 11),
        st("gl_sign_hospital_1x1", 14, 11),
        st("kp_door_colonnade_2x1", 7, 12),
        st("gl_door_loading_2x1", 1, 12),
        st("kp_door_shop_2x1", 13, 12),
        *win_row("kp_win_casement_lit", [4, 5, 10, 11], 12),
        # Grounded rooftop 3x3 helipad + landmark spire + penthouse on 10x3 central deck + wing equipment
        st("gl_prop_helipad_3x3", 4, 0),
        st("kp_prop_spire_2x2", 8, 0),
        st("kp_prop_penthouse_2x2", 10, 0),
        st("kp_prop_antenna", 3, 0),
        st("gl_prop_cooling_tower_2x2", 1, 4),
        st("kp_prop_solar_2x1", 13, 4),
    ]
    buildings.append({
        "id": "m068_20_kp_national_medical_center",
        "nameKo": "북한 중앙종합의료원",
        "nameEn": "Flagship National Medical Center",
        "category": "civic",
        "style": "kp",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 7, "y": 12, "w": 2, "h": 1, "label": "중앙종합의료원 대현관"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "권역 응급의료센터 구급반입구"},
            {"x": 13, "y": 12, "w": 2, "h": 1, "label": "외래·약국동 출입구"},
        ],
        "tags": ["중앙병원", "국립의료원", "종합의료원", "병원", "헬기장", "랜드마크", "national-medical-center", "flagship", "hospital", "helipad"],
        "stamps": b20_stamps,
    })

    return buildings


def main() -> None:
    bespoke_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke_ids)} bespoke parts: {', '.join(bespoke_ids)}")
    buildings = build_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
