#!/usr/bin/env python3
"""Wave 01 — Victorian Steampunk Workshop, Boiler & Engine Room Remake (object-gen-v2 Pure 1-Pass).

Generates 12 high-craft 3/4 top-down RM2000/RPG Maker pixel-art indoor props strictly locked
to `tiledata/steampunk-city/steampunk-fable-master.json` (pv=0, av=0, black=0, binary alpha 0/255):
  1.  `sp-ogv2-in-automaton-assembly-frame.png` (32x48, 2x3 floor)
  2.  `sp-ogv2-in-blueprint-drafting-table.png` (48x32, 3x2 floor)
  3.  `sp-ogv2-in-boiler-furnace-core.png`      (48x48, 3x3 wall)
  4.  `sp-ogv2-in-brass-pressure-manifold.png`  (48x32, 3x2 wall)
  5.  `sp-ogv2-in-clockmaker-workbench.png`     (48x32, 3x2 floor)
  6.  `sp-ogv2-in-coal-hopper-bin.png`          (32x32, 2x2 floor)
  7.  `sp-ogv2-in-copper-condenser-vat.png`     (32x48, 2x3 wall)
  8.  `sp-ogv2-in-gear-lathe-machine.png`       (48x32, 3x2 floor)
  9.  `sp-ogv2-in-parts-pigeonhole-shelf.png`   (48x48, 3x3 wall)
  10. `sp-ogv2-in-steam-turbine-dynamo.png`     (64x48, 4x3 floor)
  11. `sp-ogv2-in-tool-pegboard-cabinet.png`    (32x48, 2x3 wall)
  12. `sp-ogv2-in-valve-control-desk.png`       (48x32, 3x2 floor)
"""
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
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-remake" / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)


# Victorian Steampunk color-grade remap: replaces oversaturated canary-yellow ramps with
# authentic moody tarnished brass, warm gas stone, cool Portland ivory & walnut ramps
# (100% locked inside steampunk-fable-master.json).
_VICTORIAN_REMAP: dict[str, tuple[str, int, int]] = {
    "gilded_brass": ("antique_bronze", 13, 10),
    "gaslight_amber": ("warm_gas_stone", 13, 11),
    "gas_wash_amber": ("antique_bronze", 13, 10),
    "autumn_gold": ("antique_bronze", 13, 10),
    "marigold_awning": ("burnished_copper", 11, 9),
    "ochre_stucco": ("yorkstone_buff", 11, 10),
    "honey_bathstone": ("yorkstone_buff", 11, 10),
    "cream": ("portland_ivory", 6, 10),
    "cedar": ("walnut_burl", 5, 10),
}


def R(ramp: str, idx: int) -> RGBA:
    if ramp in _VICTORIAN_REMAP:
        target, src_max, dst_max = _VICTORIAN_REMAP[ramp]
        ramp = target
        idx = round(max(0, min(src_max, idx)) * dst_max / max(1, src_max))
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


def hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFF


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


# ==============================================================================
# Shared Victorian Steampunk Pixel-Craft Primitives
# ==============================================================================
def draw_ground_shadow(cv: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            tone = R("boiler_soot", 0) if (y < y1 and x0 + 1 < x < x1 - 1) else R("boiler_soot", 1)
            cv.set(x, y, tone)


def draw_pipe_h(cv: Canvas, x0: int, x1: int, y0: int, thick: int, ramp: str = "burnished_copper") -> None:
    """Horizontal cylindrical shaded pipe with top-left specular highlight and bottom core shadow."""
    profiles: dict[int, list[int]] = {
        2: [10, 3],
        3: [11, 7, 2],
        4: [4, 11, 7, 2],
        5: [3, 11, 8, 5, 1],
    }
    prof = profiles.get(thick, [3, 11, 8, 5, 1])
    for dy, idx in enumerate(prof):
        cv.hline(x0, x1, y0 + dy, R(ramp, idx))


def draw_pipe_v(cv: Canvas, x0: int, y0: int, y1: int, thick: int, ramp: str = "burnished_copper") -> None:
    """Vertical cylindrical shaded pipe with left-center specular highlight and right shadow."""
    profiles: dict[int, list[int]] = {
        2: [10, 3],
        3: [11, 7, 2],
        4: [4, 11, 7, 2],
        5: [3, 11, 8, 5, 1],
    }
    prof = profiles.get(thick, [3, 11, 8, 5, 1])
    for dx, idx in enumerate(prof):
        cv.vline(x0 + dx, y0, y1, R(ramp, idx))


def draw_flange_h(cv: Canvas, x: int, y_mid: int, half_h: int = 2, ramp: str = "gilded_brass") -> None:
    """Vertical flange collar clamped onto a horizontal pipe."""
    for dy in range(-half_h, half_h + 1):
        idx = 12 if dy < 0 else (9 if dy == 0 else (5 if dy < half_h else 2))
        cv.set(x, y_mid + dy, R(ramp, idx))
        cv.set(x + 1, y_mid + dy, R(ramp, max(1, idx - 2)))


def draw_flange_v(cv: Canvas, x_mid: int, y: int, half_w: int = 2, ramp: str = "gilded_brass") -> None:
    """Horizontal flange collar clamped onto a vertical pipe."""
    for dx in range(-half_w, half_w + 1):
        idx = 12 if dx < 0 else (9 if dx == 0 else (5 if dx < half_w else 2))
        cv.set(x_mid + dx, y, R(ramp, idx))
        cv.set(x_mid + dx, y + 1, R(ramp, max(1, idx - 2)))


def draw_gauge_dial(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: float = 3.4,
    needle_dx: int = 1,
    needle_dy: int = -1,
    glow: bool = False,
    shadow: bool = True,
) -> None:
    """Circular brass-bezel Victorian pressure dial with ivory/amber face & crimson needle."""
    ir = int(math.ceil(radius))
    if shadow:
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) <= radius:
                    cv.set(cx + dx + 1, cy + dy + 1, R("boiler_soot", 0))
    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            d = math.hypot(dx, dy)
            if d > radius:
                continue
            if d >= radius - 1.15:
                b_idx = 12 if (dx + dy) < -1 else (9 if (dx + dy) <= 1 else 3)
                cv.set(cx + dx, cy + dy, R("gilded_brass", b_idx))
            else:
                if glow:
                    face = R("gaslight_amber", 13 if (dx + dy) <= 0 else 10)
                else:
                    face = R("white", 6) if (dx + dy) <= 0 else R("cream", 5)
                cv.set(cx + dx, cy + dy, face)
    # Scale ticks & high-contrast crimson needle
    if radius >= 3.0:
        cv.set(cx - 2, cy, R("ink", 1))
        cv.set(cx, cy - 2, R("ink", 1))
        cv.set(cx + 2, cy, R("ink", 1))
    cv.set(cx, cy, R("crimson_enamel", 4 if glow else 5))
    cv.set(cx + needle_dx, cy + needle_dy, R("crimson_enamel", 6 if glow else 7))


def draw_red_handwheel(cv: Canvas, cx: int, cy: int, r: int = 3, shadow: bool = True) -> None:
    """Spoked crimson-enamel cast-iron steam valve wheel with brass center nut."""
    if shadow:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if 1.6 <= math.hypot(dx, dy) <= r + 0.35:
                    cv.set(cx + dx + 1, cy + dy + 1, R("boiler_soot", 0))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if d > r + 0.35:
                continue
            if d >= r - 0.85:
                idx = 10 if (dx + dy) < -1 else (8 if (dx + dy) <= 1 else 4)
                cv.set(cx + dx, cy + dy, R("crimson_enamel", idx))
            elif dx == 0 or dy == 0:
                cv.set(cx + dx, cy + dy, R("crimson_enamel", 6))
    cv.set(cx, cy, R("gilded_brass", 13))


def draw_spur_gear(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int = 3,
    ramp: str = "gilded_brass",
) -> None:
    """Crisp pixel-art clockwork spur gear with distinct orthogonal/diagonal teeth & axle."""
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            d = math.hypot(dx, dy)
            if d <= r - 0.6:
                lit = -(dx + dy)
                if abs(d - (r - 1.2)) < 0.7:
                    idx = 12 if lit > 1 else (9 if lit >= -1 else 5)
                else:
                    idx = 7 if (dx == 0 or dy == 0) else 3
                cv.set(cx + dx, cy + dy, R(ramp, idx))
    # 8 distinct teeth
    teeth = [
        (0, -r - 1), (0, r + 1), (-r - 1, 0), (r + 1, 0),
        (-r, -r), (r, -r), (-r, r), (r, r),
    ]
    for dx, dy in teeth:
        idx = 12 if (dx + dy) <= 0 else 6
        cv.set(cx + dx, cy + dy, R(ramp, idx))
    cv.set(cx, cy, R("tarnished_silver", 12))


def save_and_verify(im: Image.Image, filename: str, out_dir: Path = OUT_DIR) -> SpriteReport:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(out_dir))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Verification failed for {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return rep


# ==============================================================================
# 1. sp-ogv2-in-automaton-assembly-frame.png — 32x48 (2x3 floor)
# ==============================================================================
def build_automaton_assembly_frame() -> Image.Image:
    """Brass clockwork automaton torso suspended in riveted iron gantry cradle
    with overhead pulley, gears, copper wiring, and grounded floor shadow.
    """
    cv = Canvas(32, 48)

    # 1) Grounded floor shadow (x=2..29, y=44..46)
    draw_ground_shadow(cv, 2, 29, 44, 46)

    # 2) Heavy beveled 3/4 cast-iron assembly plinth (x=2..29, y=36..45)
    # 3/4 top steel grating deck (y=36..41)
    for y in range(36, 42):
        inset = 1 if y == 36 else 0
        for x in range(2 + inset, 30 - inset):
            if x in (2 + inset, 29 - inset) or y == 36:
                cv.set(x, y, R("boiler_soot", 1))
            else:
                grate = ((x + y) % 2 == 0) and (7 <= x <= 24) and (37 <= y <= 40)
                base = 7 if x < 14 else (6 if x < 22 else 4)
                if y == 41:
                    cv.set(x, y, R("gunmetal_blue", 9 if x < 18 else 7))
                elif grate:
                    cv.set(x, y, R("boiler_soot", 2))
                else:
                    cv.set(x, y, R("gunmetal_blue", base))
    # Automaton drop shadow projected straight down onto plinth grate
    for sx in range(11, 21):
        cv.set(sx, 38, R("boiler_soot", 1))
        cv.set(sx, 39, R("boiler_soot", 0))

    # Plinth front skirt (y=42..44) with brass hazard corner plates & rivets
    for x in range(2, 30):
        if x in (2, 29):
            cv.set(x, 42, R("boiler_soot", 0))
            cv.set(x, 43, R("boiler_soot", 0))
            cv.set(x, 44, R("boiler_soot", 0))
        elif x in (3, 4, 27, 28):
            b = 10 if x < 16 else 6
            cv.set(x, 42, R("gilded_brass", b))
            cv.set(x, 43, R("gilded_brass", b - 3))
            cv.set(x, 44, R("boiler_soot", 0))
        else:
            cv.set(x, 42, R("gunmetal_blue", 4 if x < 18 else 3))
            cv.set(x, 43, R("gunmetal_blue", 2))
            cv.set(x, 44, R("boiler_soot", 0))
    for rx in (7, 12, 19, 24):
        cv.set(rx, 42, R("pewter_zinc", 9))

    # Spare brass gear & coiled copper power cables snaking on the plinth deck
    for cx, cy, ci in (
        (8, 39, 10), (9, 40, 9), (10, 40, 8), (11, 39, 7), (12, 38, 9),
        (21, 38, 8), (22, 39, 10), (23, 40, 8), (24, 40, 6),
    ):
        cv.set(cx, cy, R("burnished_copper", ci))
    # Tiny spare brass pinion resting on front-right deck
    cv.set(23, 37, R("gilded_brass", 12))
    cv.set(24, 37, R("gilded_brass", 9))
    cv.set(23, 38, R("gilded_brass", 8))

    # 3) Riveted Iron Gantry Cradle Pillars & Overhead Hoist Beam (y=2..41)
    # Left & Right vertical riveted I-beam columns (x=3..6 and x=25..28)
    for lx in (3, 25):
        is_left = (lx == 3)
        for y in range(5, 41):
            cv.set(lx, y, R("boiler_soot", 1 if is_left else 0))
            cv.set(lx + 1, y, R("gunmetal_blue", 8 if is_left else 6))
            cv.set(lx + 2, y, R("gunmetal_blue", 5 if is_left else 3))
            cv.set(lx + 3, y, R("boiler_soot", 0))
            if y % 5 == 2 and 8 <= y <= 38:
                cv.set(lx + 1, y, R("pewter_zinc", 11 if is_left else 9))
        # Diagonal lower gusset braces anchoring pillars to deck
        if is_left:
            cv.set(7, 37, R("gunmetal_blue", 6))
            cv.set(7, 38, R("gunmetal_blue", 5))
            cv.set(8, 38, R("gunmetal_blue", 4))
            cv.set(7, 8, R("gunmetal_blue", 6))
            cv.set(8, 7, R("gunmetal_blue", 5))
        else:
            cv.set(24, 37, R("gunmetal_blue", 5))
            cv.set(24, 38, R("gunmetal_blue", 4))
            cv.set(23, 38, R("gunmetal_blue", 3))
            cv.set(24, 8, R("gunmetal_blue", 5))
            cv.set(23, 7, R("gunmetal_blue", 4))

    # Overhead 3/4 Gantry Crossbeam (x=2..29, y=2..7)
    cv.hline(2, 29, 2, R("boiler_soot", 1))
    for x in range(2, 30):
        if x in (2, 29):
            for y in range(2, 7):
                cv.set(x, y, R("boiler_soot", 0))
        else:
            # 3/4 top flange (y=3..4) + riveted front web (y=5..6)
            cv.set(x, 3, R("gunmetal_blue", 9 if x < 18 else 7))
            cv.set(x, 4, R("gunmetal_blue", 11 if x < 16 else 8))
            cv.set(x, 5, R("gunmetal_blue", 5 if x < 18 else 4))
            cv.set(x, 6, R("boiler_soot", 1))
            if x % 4 == 1:
                cv.set(x, 5, R("pewter_zinc", 10))

    # Overhead Brass Pulley Block & Hoist Chains (x=13..18, y=4..12)
    for py in range(4, 9):
        for px in range(13, 19):
            d = math.hypot(px - 15.5, py - 6.0)
            if d <= 2.7:
                idx = 12 if (px + py) < 21 else (9 if (px + py) <= 22 else 4)
                cv.set(px, py, R("gilded_brass", idx))
    cv.set(15, 6, R("boiler_soot", 1))
    cv.set(16, 6, R("tarnished_silver", 12))
    # Central vertical steel hoist chain & twin vertical shoulder suspension chains from beam lugs
    for cy in range(9, 12):
        cv.set(15, cy, R("tarnished_silver", 11 if cy % 2 else 7))
        cv.set(16, cy, R("boiler_soot", 1))
    for lx_c, is_l in ((9, True), (22, False)):
        cv.set(lx_c, 6, R("gilded_brass", 12 if is_l else 9))
        cv.set(lx_c, 7, R("gilded_brass", 9 if is_l else 6))
        for cy in range(8, 17):
            cv.set(lx_c, cy, R("tarnished_silver", (11 if is_l else 9) if cy % 2 == 0 else 5))

    # 4) Trailing Copper Wiring Loops below the suspended torso (y=28..37)
    wire_pts = [
        (13, 29, 9), (12, 30, 10), (11, 31, 10), (11, 32, 8), (11, 33, 9), (10, 34, 8), (9, 35, 9), (9, 36, 7),
        (15, 29, 8), (15, 30, 10), (16, 31, 9), (16, 32, 7), (15, 33, 6),
        (18, 29, 7), (19, 30, 9), (20, 31, 8), (20, 32, 6), (20, 33, 7), (21, 34, 8), (21, 35, 6), (21, 36, 5),
    ]
    for wx, wy, wi in wire_pts:
        cv.set(wx, wy, R("burnished_copper", wi))

    # 5) Suspended Brass Clockwork Automaton Torso (cx=15.5, y=11..29)
    # 5a) Domed Victorian Brass Head (x=13..18, y=11..16) with glowing cyan optical visor eyes
    for hy in range(11, 17):
        for hx in range(13, 19):
            if hy == 11 and hx in (13, 18):
                continue
            if hx == 13:
                col = R("gilded_brass", 6)
            elif hx == 18 or hy == 16:
                col = R("gilded_brass", 2)
            elif hy == 11:
                col = R("gilded_brass", 13 if hx <= 15 else 10)
            elif hx <= 15:
                col = R("gilded_brass", 11 if hy <= 13 else 9)
            else:
                col = R("gilded_brass", 8 if hy <= 13 else 5)
            cv.set(hx, hy, col)
    # Dark visor slot + twin glowing aether-cyan eyes
    cv.hline(14, 17, 14, R("boiler_soot", 1))
    cv.set(14, 14, R("aether_cyan", 11))
    cv.set(17, 14, R("aether_cyan", 10))
    cv.hline(14, 17, 15, R("antique_bronze", 5))

    # Neck piston collar (y=17)
    cv.set(14, 17, R("burnished_copper", 9))
    cv.set(15, 17, R("tarnished_silver", 11))
    cv.set(16, 17, R("burnished_copper", 6))
    cv.set(17, 17, R("boiler_soot", 1))

    # 5b) Sculpted Brass Ribcage Chassis & Open Clockwork Chest Cavity (x=10..21, y=18..28)
    for ty in range(18, 29):
        x_lo = 10 if ty <= 24 else 11
        x_hi = 21 if ty <= 24 else 20
        for tx in range(x_lo, x_hi + 1):
            if tx == x_lo:
                cv.set(tx, ty, R("gilded_brass", 4))
            elif tx == x_hi or ty == 28:
                cv.set(tx, ty, R("gilded_brass", 1))
            elif ty == 18:
                cv.set(tx, ty, R("gilded_brass", 12 if tx < 16 else 9))
            elif 12 <= tx <= 19 and 20 <= ty <= 26:
                # Open recessed clockwork chest cavity
                cv.set(tx, ty, R("boiler_soot", 0))
            else:
                cv.set(tx, ty, R("gilded_brass", 10 if tx < 16 else 6))

    # Exposed clockwork cogs & glowing voltaic heart inside chest cavity (x=12..19, y=20..26)
    # Left golden gear
    for gx, gy, gi in (
        (13, 21, 13), (14, 21, 11), (12, 22, 12), (13, 22, 9), (14, 22, 12),
        (13, 23, 10), (14, 23, 8),
    ):
        cv.set(gx, gy, R("gilded_brass", gi))
    # Right copper cog
    for gx, gy, gi in (
        (17, 22, 11), (18, 22, 9), (16, 23, 10), (17, 23, 7), (18, 23, 10),
        (17, 24, 9), (18, 24, 6),
    ):
        cv.set(gx, gy, R("burnished_copper", gi))
    # Glowing amber/cyan escapement core at chest center
    cv.set(15, 21, R("gaslight_amber", 13))
    cv.set(16, 21, R("gaslight_amber", 10))
    cv.set(15, 24, R("aether_cyan", 11))
    cv.set(16, 24, R("aether_cyan", 8))
    cv.hline(13, 18, 26, R("antique_bronze", 7))
    # Spine piston & waist coupling at bottom of torso (y=28..29)
    for sx, si in ((13, 9), (14, 11), (15, 9), (16, 7), (17, 5), (18, 3)):
        cv.set(sx, 28, R("antique_bronze", si))

    # 5c) Domed Brass Shoulder Pauldrons & Articulated Hanging Arms (x=7..10 and x=21..24)
    # Left shoulder & arm (brightly lit)
    for py in range(17, 21):
        for px in range(7, 11):
            if (px == 7 and py == 17) or (px == 10 and py == 20):
                continue
            idx = 13 if (px <= 8 and py <= 18) else (10 if py <= 19 else 6)
            cv.set(px, py, R("gilded_brass", idx))
    # Left upper arm rod, elbow ball joint & forearm cuff (x=7..9, y=21..30)
    for ay in range(21, 30):
        if ay == 24:
            cv.set(7, ay, R("burnished_copper", 11))
            cv.set(8, ay, R("burnished_copper", 8))
            cv.set(9, ay, R("boiler_soot", 1))
        elif ay >= 25:
            cv.set(7, ay, R("gilded_brass", 11 if ay < 28 else 8))
            cv.set(8, ay, R("gilded_brass", 7 if ay < 28 else 4))
        else:
            cv.set(8, ay, R("tarnished_silver", 11))
            cv.set(9, ay, R("gunmetal_blue", 4))
    cv.set(7, 30, R("gilded_brass", 10))
    cv.set(9, 30, R("gilded_brass", 6))

    # Right shoulder & arm (shaded 3/4 side)
    for py in range(17, 21):
        for px in range(21, 25):
            if (px == 24 and py == 17) or (px == 21 and py == 20):
                continue
            idx = 10 if (px <= 22 and py <= 18) else (7 if py <= 19 else 3)
            cv.set(px, py, R("gilded_brass", idx))
    for ay in range(21, 30):
        if ay == 24:
            cv.set(22, ay, R("burnished_copper", 9))
            cv.set(23, ay, R("burnished_copper", 6))
            cv.set(24, ay, R("boiler_soot", 0))
        elif ay >= 25:
            cv.set(23, ay, R("gilded_brass", 8 if ay < 28 else 6))
            cv.set(24, ay, R("gilded_brass", 4 if ay < 28 else 2))
        else:
            cv.set(22, ay, R("tarnished_silver", 9))
            cv.set(23, ay, R("gunmetal_blue", 3))
    cv.set(22, 30, R("gilded_brass", 8))
    cv.set(24, 30, R("gilded_brass", 4))

    return cv.im


# ==============================================================================
# 2. sp-ogv2-in-blueprint-drafting-table.png — 48x32 (3x2 floor)
# ==============================================================================
def build_blueprint_drafting_table() -> Image.Image:
    """Angled mahogany drafting desk in 3/4 view with large cyan-blue mechanical
    blueprint pinned down, brass T-square, magnifying lens, and rolled scroll tubes.
    """
    cv = Canvas(48, 32)

    # 1) Grounded floor contact shadow (x=3..45, y=28..30)
    draw_ground_shadow(cv, 3, 45, 28, 30)

    # 2) Mahogany Trestle Legs, Footrest Bar & Brass Tilt-Quadrant Arcs (y=19..29)
    # Recessed back legs (x=8..9 and x=34..35, y=20..27)
    for lx in (8, 34):
        for ly in range(20, 28):
            cv.set(lx, ly, R("darkwood", 2))
            cv.set(lx + 1, ly, R("darkwood", 1))
    # Horizontal mahogany & brass footrest stretcher bar (x=7..36, y=25..26)
    cv.hline(7, 36, 25, R("gilded_brass", 9))
    cv.hline(7, 36, 26, R("darkwood", 1))
    # Curved gilded-brass tilt-adjustment quadrant arcs under tabletop (x=10..13 and x=31..34)
    for qx, qy in ((10, 21), (11, 22), (12, 23), (13, 23), (30, 23), (31, 23), (32, 22), (33, 21)):
        cv.set(qx, qy, R("gilded_brass", 10 if qx < 22 else 7))
    cv.set(11, 21, R("gilded_brass", 13))  # locking wing-nut
    cv.set(32, 21, R("gilded_brass", 11))

    # Foreground turned mahogany trestle legs (x=5..6 and x=36..37, y=20..29)
    for lx in (5, 36):
        for ly in range(20, 29):
            ring = (ly == 24)
            cv.set(lx, ly, R("gilded_brass", 10) if ring else R("walnut_burl", 7 if lx == 5 else 5))
            cv.set(lx + 1, ly, R("gilded_brass", 5) if ring else R("darkwood", 1))
        # Brass foot ferrules (y=29)
        cv.set(lx, 29, R("gilded_brass", 10))
        cv.set(lx + 1, 29, R("gilded_brass", 4))

    # 3) Right-Side Mahogany & Brass Scroll-Tube Basket with Rolled Scrolls (x=38..45, y=9..28)
    # Rolled scroll tubes protruding up in 3/4 view (y=9..18):
    # Scroll 1 (x=39..41, y=9..17): Cream parchment engineering scroll
    for sy in range(10, 18):
        cv.set(39, sy, R("parchment_linen", 13))
        cv.set(40, sy, R("parchment_linen", 11))
        cv.set(41, sy, R("parchment_linen", 8))
    cv.set(39, 9, R("parchment_linen", 12))
    cv.set(40, 9, R("darkwood", 2))       # 3/4 hollow spiral opening
    cv.set(41, 9, R("parchment_linen", 10))

    # Scroll 2 (x=42..44, y=8..17): Rolled cyanotype blueprint tube
    for sy in range(9, 18):
        cv.set(42, sy, R("aether_cyan", 10))
        cv.set(43, sy, R("prussian_iron", 7))
        cv.set(44, sy, R("prussian_iron", 4))
    cv.set(42, 8, R("white", 6))
    cv.set(43, 8, R("prussian_iron", 2))  # 3/4 spiral core
    cv.set(44, 8, R("aether_cyan", 8))

    # Scroll 3 (x=40..42, y=12..18, foreground overlap): Copper-capped map scroll
    for sy in range(13, 19):
        cv.set(40, sy, R("parchment_linen", 13))
        cv.set(41, sy, R("parchment_linen", 10))
        cv.set(42, sy, R("parchment_linen", 7))
    cv.hline(40, 42, 12, R("burnished_copper", 10))
    cv.set(41, 12, R("burnished_copper", 5))

    # Mahogany & brass-cage scroll holder bin (x=38..45, y=17..28)
    cv.stroke_rect(38, 17, 8, 11, R("darkwood", 0))
    cv.hline(39, 44, 17, R("gilded_brass", 10))
    for by in range(18, 27):
        for bx in range(39, 45):
            if by in (20, 24):
                cv.set(bx, by, R("gilded_brass", 9 if bx < 42 else 6))
            else:
                cv.set(bx, by, R("walnut_burl", 6 if bx < 42 else 4))

    # 4) 3/4 Angled Mahogany Drafting Tabletop Plane (x=2..38, y=3..20)
    cv.stroke_rect(2, 3, 37, 18, R("darkwood", 0))
    for ty in range(4, 19):
        for tx in range(3, 38):
            grain = (((tx // 4) + ty * 2) % 5 == 0)
            if ty == 4:
                c = R("teak_varnish", 8 if tx < 25 else 6)
            elif tx == 3:
                c = R("teak_varnish", 8)
            elif tx == 37:
                c = R("walnut_burl", 3)
            else:
                base = 7 if (tx + ty) < 24 else (6 if (tx + ty) < 38 else 5)
                c = R("walnut_burl", max(3, base - 1) if grain else base)
            cv.set(tx, ty, c)

    # Raised brass-edged pencil-stop ledge at bottom of tilted board (y=19) & mahogany apron (y=20)
    for tx in range(3, 38):
        if tx in (3, 4, 36, 37):
            cv.set(tx, 19, R("gilded_brass", 12 if tx < 20 else 8))
        else:
            cv.set(tx, 19, R("teak_varnish", 9 if tx < 24 else 7))
        cv.set(tx, 20, R("darkwood", 0) if tx in (2, 38) else R("walnut_burl", 3))
    # Brass corner brackets on top corners of drafting board
    for bx, by in ((2, 3), (3, 3), (2, 4), (37, 3), (38, 3), (38, 4)):
        cv.set(bx, by, R("gilded_brass", 11 if bx < 20 else 8))

    # 5) Large Pinned Cyan-Blue Mechanical Blueprint (x=6..35, y=5..17)
    # 1px drop shadow on mahogany top
    cv.hline(7, 35, 18, R("darkwood", 1))
    cv.vline(35, 6, 18, R("darkwood", 1))
    for by in range(5, 18):
        for bx in range(6, 35):
            grid = ((bx - 6) % 4 == 0) or ((by - 5) % 4 == 0)
            cv.set(bx, by, R("aether_cyan", 3) if grid else R("prussian_iron", 3))
    # Technical sheet border & lower-right engineering title block
    cv.stroke_rect(7, 6, 27, 11, R("aether_cyan", 7))
    cv.stroke_rect(28, 13, 5, 3, R("aether_cyan", 9))
    cv.set(30, 14, R("white", 6))
    cv.set(31, 14, R("aether_cyan", 10))
    # Slight dog-ear curl at bottom-right of blueprint
    cv.set(34, 17, R("walnut_burl", 5))
    cv.set(33, 17, R("white", 6))
    cv.set(34, 16, R("coolwhite", 4))

    # Blueprint Technical Schematic: Geared Steam-Piston & Spur Wheel Assembly
    # Main schematic gear wheel centered at (15, 11)
    for dx, dy in (
        (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3),
        (-2, 3), (-1, 3), (0, 3), (1, 3), (2, 3),
        (-3, -2), (-3, -1), (-3, 0), (-3, 1), (-3, 2),
        (3, -2), (3, -1), (3, 0), (3, 1), (3, 2),
    ):
        cv.set(15 + dx, 11 + dy, R("aether_cyan", 10))
    for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        cv.set(15 + dx, 11 + dy, R("aether_cyan", 11))
    cv.hline(13, 17, 11, R("aether_cyan", 8))
    cv.vline(15, 9, 13, R("aether_cyan", 8))
    cv.set(15, 11, R("white", 6))

    # Connected piston cylinder schematic & connecting rod extending right (x=19..28, y=9..13)
    cv.hline(19, 24, 11, R("white", 6))
    cv.stroke_rect(23, 8, 6, 5, R("aether_cyan", 10))
    cv.vline(25, 9, 11, R("white", 6))
    # Dimension ticks
    cv.hline(11, 21, 15, R("aether_cyan", 7))
    cv.set(11, 14, R("aether_cyan", 10))
    cv.set(21, 14, R("aether_cyan", 10))

    # Gleaming brass thumbtacks pinning the blueprint corners
    for px, py in ((7, 6), (33, 6), (7, 16)):
        cv.set(px, py, R("gilded_brass", 13))

    # 6) Brass T-Square Hooked to Left Board Edge (x=2..23, y=12..17)
    # Ebony & brass T-head hooking over left board edge (x=2..4, y=12..17)
    for ty in range(12, 18):
        cv.set(2, ty, R("darkwood", 0))
        cv.set(3, ty, R("gilded_brass", 12 if ty <= 14 else 8))
        cv.set(4, ty, R("gilded_brass", 9 if ty <= 14 else 6))
    # Straight gilded-brass T-square ruling blade spanning x=5..23 at y=14 (+ 1px shadow at y=15)
    for bx in range(5, 24):
        cv.set(bx, 14, R("gilded_brass", 13 if bx < 13 else (11 if bx < 19 else 9)))
        if 6 <= bx <= 23:
            cv.set(bx, 15, R("prussian_iron", 1))

    # 7) Brass-Rimmed Magnifying Lens Resting Over Right Schematic (cx=28, cy=10)
    # Turned wooden handle angling down-right (30,12 -> 33,15)
    cv.set(30, 12, R("gilded_brass", 11))
    cv.set(31, 13, R("walnut_burl", 9))
    cv.set(32, 14, R("walnut_burl", 6))
    cv.set(33, 15, R("darkwood", 1))
    # Circular brass loupe bezel & magnified cyan glass lens with crisp top-left glint
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d = math.hypot(dx, dy)
            if d > 2.45:
                continue
            if d >= 1.55:
                cv.set(28 + dx, 10 + dy, R("gilded_brass", 13 if (dx + dy) <= 0 else 6))
            else:
                lens_c = R("white", 6) if (dx == -1 and dy == -1) else R("aether_cyan", 10 if (dx + dy) <= 0 else 7)
                cv.set(28 + dx, 10 + dy, lens_c)

    return cv.im


# ==============================================================================
# 3. sp-ogv2-in-boiler-furnace-core.png — 48x48 (3x3 wall)
# ==============================================================================
def build_boiler_furnace_core() -> Image.Image:
    """Monumental riveted iron & copper steam boiler furnace with arched glowing
    amber-orange firebox grate, twin brass pressure dials, and curved top copper
    exhaust pipes.
    """
    cv = Canvas(48, 48)

    # 1) Grounded shadow & wide riveted cast-iron hearth apron (x=2..45, y=38..46)
    draw_ground_shadow(cv, 2, 45, 44, 46)

    # 3/4 Hearth floor plate (x=3..44, y=38..45) bathed in warm firebox radiosity
    for y in range(38, 46):
        for x in range(3, 45):
            if x in (3, 44) or y == 45:
                cv.set(x, y, R("boiler_soot", 0))
            elif y >= 43:
                # Front hearth kerb bevel with rivets
                if 15 <= x <= 32 and y == 43:
                    cv.set(x, y, R("gas_wash_amber", 7))
                else:
                    cv.set(x, y, R("gunmetal_blue", 4 if y == 43 else 2))
            else:
                # Top plane of hearth plate with glowing amber-orange furnace light spill
                dist = math.hypot((x - 23.5) / 1.3, (y - 39.0))
                if dist < 4.8:
                    cv.set(x, y, R("gaslight_amber", 11 if dist < 2.8 else 9))
                elif dist < 7.8:
                    cv.set(x, y, R("furnace_ember", 7 if dist < 6.2 else 5))
                elif dist < 10.5:
                    cv.set(x, y, R("warm_gas_stone", 5))
                else:
                    cv.set(x, y, R("gunmetal_blue", 6 if x < 24 else 4))
    for rx in (6, 11, 36, 41):
        cv.set(rx, 43, R("pewter_zinc", 9))

    # 2) Curved Top Copper Exhaust Pipes & Brass Safety Whistle (y=1..12)
    # Left 90-deg curved copper exhaust pipe (rises from x=11..15 at y=10, bends outward-left to wall flange at x=4..8, y=2..6)
    draw_pipe_v(cv, 11, 4, 10, 5, "burnished_copper")
    draw_pipe_h(cv, 5, 14, 2, 4, "burnished_copper")
    cv.set(11, 2, R("burnished_copper", 11))
    cv.set(15, 5, R("burnished_copper", 2))
    draw_flange_h(cv, 5, 4, 2, "gilded_brass")
    draw_flange_v(cv, 13, 9, 3, "gilded_brass")

    # Right 90-deg curved copper exhaust pipe (rises from x=32..36 at y=10, bends outward-right to wall flange at x=39..42, y=2..6)
    draw_pipe_v(cv, 32, 4, 10, 5, "burnished_copper")
    draw_pipe_h(cv, 33, 42, 2, 4, "burnished_copper")
    cv.set(36, 2, R("burnished_copper", 9))
    cv.set(32, 5, R("burnished_copper", 3))
    draw_flange_h(cv, 41, 4, 2, "gilded_brass")
    draw_flange_v(cv, 34, 9, 3, "gilded_brass")

    # Central brass steam safety dome & pop-valve whistle (x=21..26, y=2..9)
    for y in range(4, 10):
        for x in range(21, 27):
            idx = 12 if x == 22 else (10 if x <= 23 else (7 if x <= 25 else 3))
            cv.set(x, y, R("gilded_brass", idx))
    cv.hline(22, 25, 3, R("gilded_brass", 11))
    cv.set(23, 2, R("gilded_brass", 13))
    cv.set(24, 2, R("gilded_brass", 8))
    cv.set(23, 1, R("white", 6))
    cv.set(24, 1, R("coolwhite", 4))

    # 3) Side Auxiliary Copper Feed Pipes & Red Shutoff Valve (x=2..7 and x=40..45, y=18..39)
    draw_pipe_v(cv, 3, 19, 39, 3, "burnished_copper")
    draw_pipe_h(cv, 3, 8, 19, 3, "burnished_copper")
    draw_flange_v(cv, 4, 28, 2, "gilded_brass")
    draw_red_handwheel(cv, 4, 24, r=2, shadow=True)

    draw_pipe_v(cv, 42, 19, 39, 3, "burnished_copper")
    draw_pipe_h(cv, 39, 44, 19, 3, "burnished_copper")
    draw_flange_v(cv, 43, 28, 2, "gilded_brass")

    # 4) Monumental Cylindrical Riveted Iron & Copper Boiler Drum (x=7..40, y=8..40)
    cx = 23.5
    for y in range(8, 41):
        # Curved 3/4 domed crown at y=8..14
        if y < 14:
            dy = (14.0 - y) / 6.0
            half_w = int(round(16.8 * math.sqrt(max(0.0, 1.0 - 0.62 * dy * dy))))
        else:
            half_w = 16
        x_lo = int(round(cx - half_w))
        x_hi = int(round(cx + half_w))
        span = max(1, x_hi - x_lo)
        for x in range(x_lo, x_hi + 1):
            t = (x - x_lo) / span  # 0.0 left -> 1.0 right
            top_lit = max(0.0, (15.0 - y) / 7.0)  # extra 3/4 top-dome brightness

            if x == x_lo or y == 8:
                cv.set(x, y, R("boiler_soot", 1))
                continue
            if x == x_hi:
                cv.set(x, y, R("boiler_soot", 0))
                continue

            # Horizontal hammered burnished-copper boiler bands at y=14..15 and y=24..25
            if y in (14, 15, 24, 25):
                if t < 0.16:
                    ci = 7
                elif t < 0.34:
                    ci = 11
                elif t < 0.56:
                    ci = 9
                elif t < 0.78:
                    ci = 6
                else:
                    ci = 3
                if y in (15, 25) and (x % 4 == 1):
                    cv.set(x, y, R("gilded_brass", 13 if t < 0.6 else 8))
                else:
                    cv.set(x, y, R("burnished_copper", ci))
                continue

            # Heavy cast-iron boiler plates with 3/4 cylindrical shading
            if t < 0.12:
                gi = 5
            elif t < 0.30:
                gi = 9
            elif t < 0.52:
                gi = 7
            elif t < 0.74:
                gi = 5
            elif t < 0.90:
                gi = 3
            else:
                gi = 4  # subtle reflected edge
            gi = min(11, gi + int(round(top_lit * 2.0)))
            cv.set(x, y, R("gunmetal_blue", gi))

            # Vertical riveted plate seams at x=11 and x=36
            if x in (11, 36) and y > 15 and (y % 3 == 1):
                cv.set(x, y, R("pewter_zinc", 11 if x == 11 else 7))

    # 3/4 Elliptical Top Boiler Crown Rim Highlight (y=9..12) so top surface of drum is explicit
    for x in range(11, 37):
        dy_rim = int(round(1.8 * math.sqrt(max(0.0, 1.0 - ((x - 23.5) / 13.5) ** 2))))
        cv.set(x, 10 + dy_rim, R("gunmetal_blue", 11 if x < 26 else 8))

    # 5) Asymmetric Industrial Cluster: Twin Circular Brass Pressure Dials + Water-Level Sight Glass (y=16..23)
    # Left brass-framed boiler water sight-glass column (x=12..14, y=16..23)
    cv.stroke_rect(12, 16, 3, 8, R("gilded_brass", 9))
    for wy in range(17, 23):
        cv.set(13, wy, R("aether_cyan", 11 if wy >= 19 else 5))
    cv.set(13, 19, R("white", 6))

    # Twin Circular Brass Pressure Dials clustered at cx=21 (cy=19) and cx=31 (cy=19) with copper capillary manifold
    cv.hline(15, 32, 22, R("burnished_copper", 8))
    cv.vline(21, 22, 24, R("burnished_copper", 10))
    cv.vline(31, 22, 24, R("burnished_copper", 8))
    draw_gauge_dial(cv, 21, 19, radius=3.4, needle_dx=1, needle_dy=-1, glow=False, shadow=True)
    draw_gauge_dial(cv, 31, 19, radius=3.0, needle_dx=2, needle_dy=0, glow=True, shadow=True)

    # 6) Arched Glowing Amber-Orange Firebox Doorway & Iron Grate (x=13..34, y=26..40)
    arch_cx = 23.5
    arch_spring = 32.0
    for y in range(26, 41):
        for x in range(13, 35):
            px = x + 0.5
            py = y + 0.5
            if py <= arch_spring:
                d = math.hypot((px - arch_cx) / 10.5, (py - arch_spring) / 6.2)
            else:
                d = abs(px - arch_cx) / 10.5
            if d > 1.02:
                continue

            if d >= 0.87:
                # Heavy cast-iron & bronze outer arch surround
                lit = (px < arch_cx) and (py < 34)
                cv.set(x, y, R("antique_bronze", 8 if lit else 3))
            elif d >= 0.73:
                # Inner bevel glowing with reflected orange furnace heat
                cv.set(x, y, R("furnace_ember", 8 if px > arch_cx else 6))
            else:
                # Incandescent roaring coal & flame firebox interior
                core_d = math.hypot((px - arch_cx) / 7.5, (py - 35.5) / 5.5)
                flicker = hash2d(x, y, 77) % 3
                if core_d < 0.36:
                    col = R("white", 6) if flicker == 0 else R("gaslight_amber", 13)
                elif core_d < 0.62:
                    col = R("gaslight_amber", 12 if flicker != 2 else 11)
                elif core_d < 0.85:
                    col = R("furnace_ember", 10 if flicker == 0 else 9)
                else:
                    col = R("furnace_ember", 7 if py > 31 else 5)
                cv.set(x, y, col)

    # Rivets around the arched firebox casting
    for rx, ry in ((14, 34), (14, 38), (33, 34), (33, 38), (16, 29), (31, 29), (23, 26), (24, 26)):
        cv.set(rx, ry, R("gilded_brass", 12 if rx <= 24 else 8))

    # Vertical & horizontal dark cast-iron firebox grate bars silhouetted against roaring flames!
    for gx in (18, 21, 23, 26, 29):
        for gy in range(30, 40):
            # Only draw inside the fire opening
            if cv.get(gx, gy) not in (TRANSPARENT,):
                if gy == 30 and gx in (18, 29):
                    continue
                # Dark iron bar with hot orange edge glint at bottom
                cv.set(gx, gy, R("furnace_ember", 3) if gy in (34, 35) else R("boiler_soot", 0))
    # Horizontal grate crossbar at y=35 & glowing coal bed lumps at y=39..40
    for gx in range(16, 32):
        cv.set(gx, 35, R("boiler_soot", 1) if gx % 3 != 0 else R("furnace_ember", 5))
        cv.set(gx, 39, R("furnace_ember", 9 if gx % 2 == 0 else 4))
        cv.set(gx, 40, R("boiler_soot", 0))

    return cv.im


# ==============================================================================
# 4. sp-ogv2-in-brass-pressure-manifold.png — 48x32 (3x2 wall)
# ==============================================================================
def build_brass_pressure_manifold() -> Image.Image:
    """Wall-mounted copper & brass steam pipe manifold with 3 circular pressure
    gauges, red-painted iron handwheel valves, and riveted wall brackets.
    """
    cv = Canvas(48, 32)

    # 1) 3/4 Wall relief drop shadow (bottom y=28..29, right x=45..46)
    cv.hline(4, 45, 29, R("boiler_soot", 0))
    cv.vline(45, 5, 28, R("boiler_soot", 0))

    # 2) Riveted Cast-Iron Wall Mounting Backplate & 3 Vertical Anchor Brackets
    # Main horizontal iron mounting beam (x=3..44, y=6..27)
    cv.stroke_rect(3, 6, 42, 22, R("boiler_soot", 0))
    cv.hline(4, 43, 7, R("gunmetal_blue", 8))  # 3/4 top bevel highlight
    for y in range(8, 27):
        for x in range(4, 44):
            if x == 4:
                cv.set(x, y, R("gunmetal_blue", 6))
            elif x == 43 or y == 26:
                cv.set(x, y, R("boiler_soot", 1))
            else:
                cv.set(x, y, R("gunmetal_blue", 3 if (x + y) % 7 != 0 else 4))

    # 3 Heavy Vertical Riveted Wall Anchor Brackets at x=9..13, x=22..26, x=35..39 (y=2..29)
    gauge_centers = (11, 24, 37)
    for cx in gauge_centers:
        for y in range(2, 30):
            for x in range(cx - 2, cx + 3):
                if x in (cx - 2, cx + 2) or y in (2, 29):
                    cv.set(x, y, R("boiler_soot", 0))
                elif y == 3:
                    cv.set(x, y, R("gunmetal_blue", 9))
                else:
                    cv.set(x, y, R("gunmetal_blue", 6 if x <= cx else 4))
        # Top & bottom wall-bolt rivets
        cv.set(cx - 1, 28, R("pewter_zinc", 11))
        cv.set(cx + 1, 28, R("pewter_zinc", 8))

    # Corner rivets on backplate
    for rx, ry in ((5, 9), (5, 25), (42, 9), (42, 25), (17, 9), (17, 25), (30, 9), (30, 25)):
        cv.set(rx, ry, R("pewter_zinc", 10))

    # 3) Horizontal & Vertical Copper & Brass Steam Pipe Manifold
    # Upper main burnished-copper steam header (x=1..46, y=12..15, 4px thick)
    draw_pipe_h(cv, 1, 46, 12, 4, "burnished_copper")
    # Lower gilded-brass return header (x=2..45, y=22..24, 3px thick)
    draw_pipe_h(cv, 2, 45, 22, 3, "gilded_brass")

    # End wall-entry bolted flanges at left (x=1..2) & right (x=45..46)
    draw_flange_h(cv, 1, 13, 2, "gilded_brass")
    draw_flange_h(cv, 45, 13, 2, "gilded_brass")
    draw_flange_h(cv, 2, 23, 2, "antique_bronze")
    draw_flange_h(cv, 44, 23, 2, "antique_bronze")
    # Intermediate pipe union collars between bays (x=17, x=30)
    draw_flange_h(cv, 17, 13, 2, "gilded_brass")
    draw_flange_h(cv, 30, 13, 2, "gilded_brass")

    # 3 Vertical Copper/Brass Riser Branches & Brass T-Junction Blocks
    for cx in gauge_centers:
        # Vertical riser connecting gauge (y=9) -> upper header (y=13) -> valve (y=19) -> lower header (y=23) -> drain stub (y=27)
        draw_pipe_v(cv, cx - 1, 9, 27, 3, "burnished_copper")
        # Forged brass T-junction manifold blocks on upper & lower headers
        for by in range(11, 16):
            for bx in range(cx - 2, cx + 3):
                idx = 12 if (bx < cx and by <= 13) else (9 if bx <= cx else 5)
                cv.set(bx, by, R("gilded_brass", idx))
        for by in range(21, 25):
            for bx in range(cx - 2, cx + 3):
                idx = 11 if (bx < cx and by <= 22) else (8 if bx <= cx else 4)
                cv.set(bx, by, R("gilded_brass", idx))
        # Small verdigris condensation patina accent under lower brass union
        cv.set(cx, 25, R("verdigris_mint", 6))

    # 4) 3 Circular Pressure Gauges Perched Atop Manifold Risers (cy=6)
    needles = [(-1, -1), (1, -1), (2, 0)]
    for (cx, (ndx, ndy)) in zip(gauge_centers, needles):
        draw_gauge_dial(cv, cx, 6, radius=3.5, needle_dx=ndx, needle_dy=ndy, glow=(cx == 37), shadow=True)

    # 5) 3 Red-Painted Spoked Iron Handwheel Valves (cy=18)
    for cx in gauge_centers:
        draw_red_handwheel(cv, cx, 18, r=3, shadow=True)

    return cv.im


# ==============================================================================
# 5. sp-ogv2-in-clockmaker-workbench.png — 48x32 (3x2 floor)
# ==============================================================================
def build_clockmaker_workbench() -> Image.Image:
    """Sturdy oak watchmaker workbench with brass vise, precision gear trays,
    warm green-shaded desk lamp, tiny screwdrivers, and pocket-watch cogs.
    """
    cv = Canvas(48, 32)

    # 1) Grounded floor shadow (x=3..44, y=28..30)
    draw_ground_shadow(cv, 3, 44, 28, 30)

    # 2) Sturdy Oak Workbench Base, Lower Tool Shelf & Front Drawers (y=18..29)
    # Recessed back legs (x=6..7 and x=40..41, y=21..27)
    for lx in (6, 40):
        for ly in range(21, 28):
            cv.set(lx, ly, R("darkwood", 2))
            cv.set(lx + 1, ly, R("darkwood", 1))
    # Lower oak stretcher shelf (x=6..41, y=25..26) with small brass oiler & wood parts box
    cv.hline(6, 41, 25, R("teak_varnish", 6))
    cv.hline(6, 41, 26, R("darkwood", 1))
    cv.fill_rect(14, 23, 5, 2, R("walnut_burl", 5))
    cv.hline(14, 18, 22, R("teak_varnish", 8))
    cv.set(29, 23, R("gilded_brass", 11))
    cv.set(30, 23, R("gilded_brass", 7))
    cv.set(29, 24, R("gilded_brass", 9))
    cv.set(30, 24, R("gilded_brass", 5))

    # Front 3-drawer watchmaker apron (x=6..41, y=18..22)
    cv.fill_rect(6, 18, 36, 5, R("darkwood", 0))
    drawer_spans = [(7, 17), (19, 28), (30, 40)]
    for x0, x1 in drawer_spans:
        for dy in range(19, 22):
            for dx in range(x0, x1 + 1):
                cv.set(dx, dy, R("teak_varnish", 7 if dy == 19 else 5))
        mid = (x0 + x1) // 2
        cv.set(mid, 20, R("gilded_brass", 12))
        cv.set(mid + 1, 20, R("gilded_brass", 9))

    # Foreground stout square oak legs (x=4..5 and x=42..43, y=18..29)
    for lx in (4, 42):
        for ly in range(18, 29):
            cv.set(lx, ly, R("teak_varnish", 8 if lx == 4 else 6))
            cv.set(lx + 1, ly, R("walnut_burl", 4 if lx == 4 else 3))
        cv.set(lx, 29, R("darkwood", 1))
        cv.set(lx + 1, 29, R("darkwood", 0))

    # 3) 3/4 Oak Workbench Tabletop with Raised Catch-Gallery Rim (x=3..44, y=6..18)
    cv.stroke_rect(3, 6, 42, 13, R("darkwood", 0))
    # Raised 3-sided oak screw-catch gallery rail along back (y=6..7) & sides (x=4, x=43)
    cv.hline(4, 43, 6, R("teak_varnish", 10))
    cv.hline(4, 43, 7, R("teak_varnish", 6))
    cv.vline(4, 7, 16, R("teak_varnish", 9))
    cv.vline(43, 7, 16, R("teak_varnish", 5))

    # Oak work surface (x=5..42, y=8..16) with warm amber light pool under the green lamp (cx=30, cy=12)
    for y in range(8, 17):
        for x in range(5, 43):
            grain = (((x // 4) + y * 3) % 6 == 0)
            lamp_d = math.hypot((x - 30.0) / 1.35, (y - 12.5))
            if y == 8:
                # 1px gallery shadow
                cv.set(x, y, R("walnut_burl", 4))
            elif lamp_d < 4.5:
                cv.set(x, y, R("gaslight_amber", 11 if not grain else 10))
            elif lamp_d < 7.5:
                cv.set(x, y, R("gas_wash_amber", 9 if not grain else 8))
            else:
                idx = 8 if x < 24 else 7
                if grain:
                    idx -= 1
                cv.set(x, y, R("teak_varnish", idx))
    # Crisp 1px front bullnose oak highlight lip (y=17)
    for x in range(4, 44):
        cv.set(x, 17, R("gaslight_amber", 11) if 24 <= x <= 35 else R("teak_varnish", 9 if x < 24 else 7))

    # 4) Front-Left Mounted Brass & Steel Watchmaker Bench Vise (x=5..12, y=11..20)
    # Rear fixed jaw & anvil body (x=6..11, y=11..15)
    for vy in range(11, 16):
        for vx in range(6, 12):
            if vx == 11:
                cv.set(vx, vy, R("darkwood", 1))
            elif vy == 11:
                cv.set(vx, vy, R("gilded_brass", 12 if vx < 9 else 9))
            else:
                cv.set(vx, vy, R("gilded_brass", 9 if vx < 9 else 6))
    # Small golden watch bezel clamped between jaws at y=13
    cv.hline(7, 9, 13, R("tarnished_silver", 12))
    cv.set(8, 13, R("gilded_brass", 13))
    # Front movable jaw & overhanging screw spindle + T-handle bar (y=15..20)
    cv.hline(6, 10, 15, R("gilded_brass", 11))
    cv.fill_rect(7, 16, 3, 3, R("gunmetal_blue", 6))
    cv.set(8, 18, R("gilded_brass", 12))
    cv.hline(6, 10, 19, R("tarnished_silver", 11))  # T-bar vise handle
    cv.set(6, 19, R("gilded_brass", 12))
    cv.set(10, 19, R("gilded_brass", 9))

    # 5) Compartmentalized Precision Gear Trays (x=13..22, y=9..14)
    cv.stroke_rect(13, 9, 10, 6, R("darkwood", 1))
    cv.fill_rect(14, 10, 8, 4, R("darkwood", 0))
    cv.vline(17, 10, 13, R("walnut_burl", 5))
    cv.vline(20, 10, 13, R("walnut_burl", 5))
    cv.hline(14, 21, 12, R("walnut_burl", 5))
    # Tiny glittering golden & copper watch cogs sorted in the compartments
    cv.set(15, 10, R("gilded_brass", 13))
    cv.set(16, 11, R("gilded_brass", 10))
    cv.set(18, 10, R("burnished_copper", 11))
    cv.set(19, 11, R("burnished_copper", 9))
    cv.set(21, 10, R("gilded_brass", 12))
    cv.set(15, 13, R("tarnished_silver", 12))
    cv.set(18, 13, R("gilded_brass", 13))
    cv.set(19, 13, R("gilded_brass", 11))
    cv.set(21, 13, R("burnished_copper", 10))

    # 6) Open Pocket-Watch Mechanism & Tiny Screwdrivers on Jeweler's Mat (x=23..37, y=10..16)
    # Rich dark burgundy velvet jeweler's work mat with dark border so gold pocket-watch pops sharply
    cv.stroke_rect(23, 10, 10, 6, R("darkwood", 1))
    for my in range(11, 15):
        for mx in range(24, 32):
            cv.set(mx, my, R("burgundy_velvet", 3 if (mx + my) % 2 == 0 else 2))
    # Open golden pocket-watch movement (x=25..29, y=11..15) + crown loop at (24,13)
    cv.set(24, 13, R("gilded_brass", 13))
    for wy in range(11, 15):
        for wx in range(25, 29):
            is_rim = (wx in (25, 28)) or (wy in (11, 14))
            if is_rim:
                cv.set(wx, wy, R("gilded_brass", 13 if (wx + wy) <= 38 else 9))
            else:
                # Exposed inner ruby jewel & dark escapement wheel contrast
                cv.set(wx, wy, R("crimson_enamel", 9) if (wx == 26 and wy == 12) else R("gilded_brass", 11))
    # Tiny loose watch cogs glinting on right edge of dark velvet mat
    cv.set(30, 11, R("gilded_brass", 13))
    cv.set(31, 13, R("burnished_copper", 11))
    # Tiny precision screwdrivers laid beside mat in warm lamp light (x=34..37, y=11..15)
    cv.set(34, 11, R("tarnished_silver", 12))
    cv.set(34, 12, R("tarnished_silver", 9))
    cv.set(34, 13, R("crimson_enamel", 8))
    cv.set(34, 14, R("crimson_enamel", 5))
    cv.set(36, 12, R("tarnished_silver", 12))
    cv.set(36, 13, R("tarnished_silver", 9))
    cv.set(36, 14, R("walnut_burl", 7))
    cv.set(36, 15, R("darkwood", 2))

    # 7) Articulated Brass Desk Lamp with Warm Green Banker's Shade (x=31..42, y=2..12)
    # Weighted circular brass lamp base on right back corner of desk (x=38..42, y=9..12)
    for bx in range(38, 43):
        cv.set(bx, 11, R("gilded_brass", 11 if bx <= 40 else 7))
        cv.set(bx, 12, R("darkwood", 1))
    cv.hline(39, 41, 10, R("gilded_brass", 12))
    # Curved brass gooseneck arm rising at x=40..41 (y=3..9) and arching over to shade at x=35 (y=2..3)
    for ly in range(4, 10):
        cv.set(40, ly, R("gilded_brass", 12))
        cv.set(41, ly, R("gilded_brass", 6))
    for lx in range(35, 41):
        cv.set(lx, 2, R("gilded_brass", 12))
        cv.set(lx, 3, R("gilded_brass", 7))

    # Iconic Victorian emerald-green glass banker's lamp shade (x=30..37, y=3..7)
    shade_rows = [
        (3, 32, 36),
        (4, 31, 37),
        (5, 30, 37),
        (6, 30, 37),
    ]
    for sy, x_lo, x_hi in shade_rows:
        for sx in range(x_lo, x_hi + 1):
            if sx == x_lo:
                c = R("glazed_emerald", 11)
            elif sx == x_lo + 1 and sy <= 5:
                c = R("glazed_emerald", 13)  # glossy green glass specular rib
            elif sx < (x_lo + x_hi) // 2 + 1:
                c = R("british_racing_green", 8)
            elif sx < x_hi:
                c = R("british_racing_green", 5)
            else:
                c = R("british_racing_green", 2)
            cv.set(sx, sy, c)
    # Glowing warm incandescent bulb & brass rim along underside of shade (y=7)
    cv.set(30, 7, R("gilded_brass", 10))
    for sx in range(31, 37):
        cv.set(sx, 7, R("gaslight_amber", 13 if sx in (33, 34) else 11))
    cv.set(37, 7, R("gilded_brass", 6))

    return cv.im


# ==============================================================================
# 6. sp-ogv2-in-coal-hopper-bin.png — 32x32 (2x2 floor)
# ==============================================================================
def build_coal_hopper_bin() -> Image.Image:
    """Riveted iron coal hopper chute brimming with faceted dark charcoal/anthracite
    lumps, with side shovel leaning against frame.
    """
    cv = Canvas(32, 32)

    # 1) Grounded floor shadow (x=2..30, y=28..30)
    draw_ground_shadow(cv, 2, 30, 28, 30)

    # 2) Riveted Cast-Iron Hopper Frame & Tapered Chute Body (x=2..24, y=6..29)
    # Stout angle-iron corner legs at bottom (x=3..5 and x=21..23, y=23..29)
    for lx, is_left in ((3, True), (21, False)):
        for ly in range(23, 30):
            cv.set(lx, ly, R("boiler_soot", 0))
            cv.set(lx + 1, ly, R("gunmetal_blue", 7 if is_left else 5))
            cv.set(lx + 2, ly, R("boiler_soot", 1 if is_left else 0))
        cv.set(lx + 1, 28, R("pewter_zinc", 9))

    # Tapered riveted iron hopper 3/4 left side plane (x_lo..6) & front face (7..x_hi)
    for y in range(13, 27):
        taper = (y - 13) // 5  # 0 -> 2px inward taper toward chute bottom
        x_lo = 2 + taper
        x_hi = 24 - taper
        corner_x = 6
        for x in range(x_lo, x_hi + 1):
            if x in (x_lo, x_hi) or y == 26:
                cv.set(x, y, R("boiler_soot", 0))
            elif x == corner_x:
                # Crisp 3/4 vertical corner angle-iron ridge separating left side & front face
                cv.set(x, y, R("gunmetal_blue", 10 if y == 13 else 8))
            elif y == 13:
                cv.set(x, y, R("gunmetal_blue", 10 if x < corner_x else (8 if x < 16 else 6)))
            elif y == 19:
                cv.set(x, y, R("gunmetal_blue", 8 if x < corner_x else (6 if x < 16 else 5)))
            else:
                base = 7 if x < corner_x else (5 if x < 15 else 3)
                cv.set(x, y, R("gunmetal_blue", base))
        if y in (15, 17, 21, 24):
            cv.set(corner_x + 1, y, R("pewter_zinc", 10))
            cv.set(x_hi - 2, y, R("pewter_zinc", 7))

    # Projecting Lower Front Coal-Gate Discharge Hatch (x=8..18, y=20..28)
    cv.stroke_rect(8, 20, 11, 8, R("boiler_soot", 0))
    cv.hline(9, 17, 20, R("gunmetal_blue", 8))
    for hy in range(21, 27):
        for hx in range(9, 18):
            cv.set(hx, hy, R("boiler_soot", 2 if hy < 25 else 1))
    # Brass slide-gate handle & spilled anthracite lumps at base
    cv.hline(11, 15, 22, R("gilded_brass", 10))
    cv.set(13, 21, R("gilded_brass", 13))
    for cx, cy, ci in ((9, 28, 5), (10, 28, 2), (12, 29, 6), (13, 29, 1), (16, 28, 5), (17, 28, 1)):
        cv.set(cx, cy, R("gunmetal_blue", ci) if ci >= 5 else R("boiler_soot", ci))

    # 3) 3/4 Open Top Rim Collar (x=2..24, y=6..13) & Brimming Faceted Anthracite Coal Heap (y=3..12)
    cv.stroke_rect(2, 6, 23, 8, R("boiler_soot", 0))
    cv.hline(3, 23, 6, R("gunmetal_blue", 8))
    cv.vline(3, 7, 12, R("gunmetal_blue", 7))
    cv.vline(23, 7, 12, R("gunmetal_blue", 4))
    # Brass corner gussets on hopper rim
    for gx, gy in ((2, 6), (3, 6), (23, 6), (24, 6), (2, 13), (3, 13), (23, 13), (24, 13)):
        cv.set(gx, gy, R("antique_bronze", 9 if gx < 14 else 6))

    # Mound silhouette of chunky dark anthracite coal rising to y=3 in center
    for y in range(3, 13):
        if y == 3:
            x0, x1 = 10, 16
        elif y == 4:
            x0, x1 = 7, 19
        elif y == 5:
            x0, x1 = 5, 21
        else:
            x0, x1 = 4, 22
        for x in range(x0, x1 + 1):
            # Base deep coal shadow
            cv.set(x, y, R("boiler_soot", 0 if (x + y) % 2 == 0 else 1))

    # Hand-sculpted 2x2 / 3x2 crystalline anthracite coal lumps with glossy top-left cleavage facets
    coal_lumps = [
        (11, 3), (14, 4), (8, 5), (17, 5),
        (5, 7), (9, 7), (13, 6), (16, 7), (19, 7),
        (6, 9), (10, 9), (14, 9), (18, 9), (20, 10),
        (5, 11), (8, 11), (12, 11), (16, 11), (19, 11),
    ]
    for lx, ly in coal_lumps:
        cv.set(lx, ly, R("gunmetal_blue", 7))          # sharp glossy anthracite specular facet
        cv.set(lx + 1, ly, R("boiler_soot", 4))        # mid slate facet
        cv.set(lx, ly + 1, R("kuro", 2))               # dark charcoal face
        cv.set(lx + 1, ly + 1, R("boiler_soot", 0))    # deep crevice shadow
    # Subtle warm ember-dust glint inside central coal pile
    cv.set(13, 8, R("furnace_ember", 6))
    cv.set(15, 10, R("gas_wash_amber", 6))

    # 4) Side Coal Shovel Leaning Against Right Hopper Frame (x=23..30, y=5..29)
    # Wooden D-grip handle at top (x=26..29, y=5..8)
    cv.hline(26, 29, 5, R("teak_varnish", 10))
    cv.set(26, 6, R("teak_varnish", 9))
    cv.set(29, 6, R("walnut_burl", 5))
    cv.set(26, 7, R("teak_varnish", 8))
    cv.set(27, 7, R("teak_varnish", 9))
    cv.set(28, 7, R("walnut_burl", 6))
    cv.set(29, 7, R("darkwood", 1))
    # Angled ashwood shaft leaning down-left slightly (y=8..21)
    for sy in range(8, 22):
        sx = 27 if sy < 15 else 26
        cv.set(sx, sy, R("teak_varnish", 9))
        cv.set(sx + 1, sy, R("darkwood", 1))
    # Riveted iron socket collar (y=21..22) & broad flared steel coal-scoop blade (x=23..29, y=22..29)
    cv.set(26, 21, R("pewter_zinc", 11))
    cv.set(27, 21, R("gunmetal_blue", 4))
    for by in range(22, 30):
        w_expand = min(3, (by - 21))
        bx0 = 26 - w_expand
        bx1 = min(29, 27 + (w_expand // 2))
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or by == 22:
                cv.set(bx, by, R("pewter_zinc", 10))  # bright steel scoop edge
            elif bx == bx1 or by == 29:
                cv.set(bx, by, R("boiler_soot", 0))
            elif by >= 26 and bx0 < bx < bx1:
                # Dark coal dust residue in hollow of scoop + bright steel bottom lip at y=28
                cv.set(bx, by, R("pewter_zinc", 9) if by == 28 else R("boiler_soot", 2))
            else:
                cv.set(bx, by, R("gunmetal_blue", 6 if bx <= 26 else 4))

    return cv.im


# ==============================================================================
# 7. sp-ogv2-in-copper-condenser-vat.png — 32x48 (2x3 wall)
# ==============================================================================
def build_copper_condenser_vat() -> Image.Image:
    """Tall cylindrical hammered copper distillation/condenser tank with coiled
    brass cooling tubes, sight-glass showing glowing cyan fluid, and riveted iron feet.
    """
    cv = Canvas(32, 48)

    # 1) Grounded floor shadow (x=4..27, y=44..46)
    draw_ground_shadow(cv, 4, 27, 44, 46)

    # 2) Heavy Riveted Cast-Iron Pedestal Cradle & Claw Feet (y=38..45)
    # Iron base ring (x=6..25, y=39..41)
    for y in range(39, 42):
        for x in range(6, 26):
            if x in (6, 25) or y == 41:
                cv.set(x, y, R("boiler_soot", 0))
            else:
                cv.set(x, y, R("gunmetal_blue", 7 if x < 13 else (5 if x < 20 else 3)))
    # 3 Stout Riveted Iron Feet (left x=5..8, center-front x=14..17, right x=23..26)
    for fx0, is_lit in ((5, True), (14, True), (23, False)):
        for fy in range(40, 46):
            for fx in range(fx0, fx0 + 4):
                if fx in (fx0, fx0 + 3) or fy == 45:
                    cv.set(fx, fy, R("boiler_soot", 0))
                else:
                    cv.set(fx, fy, R("gunmetal_blue", 8 if (is_lit and fx == fx0 + 1) else 4))
        cv.set(fx0 + 1, 42, R("pewter_zinc", 11 if is_lit else 8))
    # Lower brass drain spigot cock under center tank (x=15..16, y=37..39)
    cv.set(15, 38, R("gilded_brass", 12))
    cv.set(16, 38, R("crimson_enamel", 9))

    # 3) Top Domed Copper Cap & Curved Vapor Swan-Neck Manifold (y=1..12)
    # Overhead curved copper distillate neck (arching from center x=13..17 up and right to wall x=21..26)
    draw_pipe_v(cv, 14, 2, 7, 4, "gilded_brass")
    draw_pipe_h(cv, 15, 25, 2, 3, "burnished_copper")
    draw_flange_v(cv, 15, 6, 3, "gilded_brass")
    draw_flange_h(cv, 24, 3, 2, "gilded_brass")

    # 4) Tall Cylindrical Hammered Copper Tank Body (x=6..25, y=6..39)
    cx = 15.5
    for y in range(6, 40):
        # 3/4 elliptical domed copper crown (y=6..12)
        if y < 12:
            dy = (12.0 - y) / 6.0
            half_w = int(round(9.8 * math.sqrt(max(0.0, 1.0 - 0.72 * dy * dy))))
        else:
            half_w = 9
        x_lo = int(round(cx - half_w))
        x_hi = int(round(cx + half_w))
        span = max(1, x_hi - x_lo)
        for x in range(x_lo, x_hi + 1):
            t = (x - x_lo) / span
            if x == x_lo or y == 6:
                cv.set(x, y, R("burnished_copper", 1))
                continue
            if x == x_hi or y == 39:
                cv.set(x, y, R("burnished_copper", 0))
                continue

            # Horizontal riveted gilded-brass structural hoop bands (y=12..13 and y=36..37)
            if y in (12, 13, 36, 37):
                bi = 8 if t < 0.15 else (12 if t < 0.38 else (9 if t < 0.65 else (6 if t < 0.86 else 3)))
                if y in (12, 36) and (x % 3 == 1):
                    cv.set(x, y, R("gilded_brass", 13 if t < 0.65 else 9))
                else:
                    cv.set(x, y, R("gilded_brass", bi))
                continue

            # Cylindrical hammered burnished-copper shading + subtle deterministic hammer dimples
            dimple = (hash2d(x // 2, y // 2, 19) % 4 == 0)
            if t < 0.14:
                ci = 6
            elif t < 0.34:
                ci = 11 if not dimple else 10
            elif t < 0.56:
                ci = 9 if not dimple else 8
            elif t < 0.78:
                ci = 6 if not dimple else 5
            elif t < 0.91:
                ci = 3
            else:
                ci = 5  # reflected rim light
            if y < 11:
                ci = min(11, ci + 1)
            cv.set(x, y, R("burnished_copper", ci))

    # Subtle verdigris patina streaks below upper hoop band + 3/4 elliptical copper crown seam (y=9..10)
    for x in range(8, 24):
        dy_crown = 1 if 11 <= x <= 20 else 0
        cv.set(x, 9 + dy_crown, R("burnished_copper", 11 if x < 17 else 8))
    for vx, vy in ((8, 14), (21, 14), (22, 15), (9, 38), (22, 38)):
        cv.set(vx, vy, R("verdigris_mint", 6))

    # 5) External Helical Coiled Brass Cooling Tubes Wrapping the Vessel (y=15..34)
    # 4 helical coil turns protruding cleanly beyond left (x=3..6) & right (x=25..28) cylinder edges!
    coil_turns_y = (16, 21, 26, 31)
    for cy0 in coil_turns_y:
        # Left protruding brass coil elbow (x=3..6, y=cy0..cy0+2)
        cv.set(4, cy0 - 1, R("gilded_brass", 9))
        cv.set(3, cy0, R("gilded_brass", 12))
        cv.set(4, cy0, R("gilded_brass", 13))
        cv.set(5, cy0, R("gilded_brass", 11))
        cv.set(3, cy0 + 1, R("gilded_brass", 8))
        cv.set(4, cy0 + 1, R("gilded_brass", 9))
        cv.set(5, cy0 + 1, R("gilded_brass", 6))
        cv.set(4, cy0 + 2, R("boiler_soot", 0))

        # Right protruding brass coil elbow (x=25..28, y=cy0+1..cy0+3)
        ry0 = cy0 + 1
        cv.set(27, ry0 - 1, R("gilded_brass", 6))
        cv.set(26, ry0, R("gilded_brass", 9))
        cv.set(27, ry0, R("gilded_brass", 10))
        cv.set(28, ry0, R("gilded_brass", 6))
        cv.set(26, ry0 + 1, R("gilded_brass", 5))
        cv.set(27, ry0 + 1, R("gilded_brass", 6))
        cv.set(28, ry0 + 1, R("gilded_brass", 2))
        cv.set(27, ry0 + 2, R("boiler_soot", 0))

        # Slanted front helical brass tube pass across the copper drum
        for x in range(6, 26):
            ty = cy0 + ((x - 6) // 10)
            t = (x - 6) / 19.0
            hi = 13 if t < 0.38 else (10 if t < 0.68 else 6)
            sh = 8 if t < 0.38 else (6 if t < 0.68 else 2)
            cv.set(x, ty, R("gilded_brass", hi))
            cv.set(x, ty + 1, R("gilded_brass", sh))
            cv.set(x, ty + 2, R("burnished_copper", 1))  # 1px cast shadow on copper wall

    # 6) Central Vertical Brass-Framed Sight-Glass Showing Glowing Cyan Fluid (x=12..19, y=15..35)
    # Drawn over the front coil passes so the sight-glass housing sits proudly on the front!
    cv.stroke_rect(12, 15, 8, 20, R("burnished_copper", 0))
    for y in range(16, 34):
        cv.set(13, y, R("gilded_brass", 12))
        cv.set(18, y, R("gilded_brass", 6))
    cv.hline(13, 18, 16, R("gilded_brass", 12))
    cv.hline(13, 18, 33, R("gilded_brass", 7))
    # Corner brass bolts on sight-glass frame
    for bx, by in ((13, 16), (18, 16), (13, 24), (18, 24), (13, 33), (18, 33)):
        cv.set(bx, by, R("gilded_brass", 13 if bx == 13 else 9))

    # Recessed sight-glass column (x=14..17, y=17..32)
    for y in range(17, 33):
        for x in range(14, 18):
            if y <= 19:
                # Dark pressurized vapor headspace above fluid
                cv.set(x, y, R("glass", 4) if x == 14 else R("glass", 1))
            elif y == 20:
                # Glowing cyan fluid meniscus surface
                cv.set(x, y, R("white", 6) if x in (14, 15) else R("aether_cyan", 11))
            else:
                # Luminous glowing aether-cyan condensate column
                idx = 11 if x == 14 else (9 if x in (15, 16) else 6)
                cv.set(x, y, R("aether_cyan", idx))
    # Rising effervescent cyan/white bubbles inside sight-glass
    for bx, by in ((15, 29), (16, 26), (15, 23)):
        cv.set(bx, by, R("white", 6))
    # Measurement level ticks along right bezel
    for ty in (20, 23, 26, 29):
        cv.set(17, ty, R("aether_cyan", 4))

    return cv.im


# ==============================================================================
# 8. sp-ogv2-in-gear-lathe-machine.png — 48x32 (3x2 floor)
# ==============================================================================
def build_gear_lathe_machine() -> Image.Image:
    """Heavy cast-iron metalworking gear lathe on stout legs with spinning brass
    chuck, handwheels, cutting carriage, and brass shavings tray.
    """
    cv = Canvas(48, 32)

    # 1) Grounded floor shadow (x=3..45, y=28..30)
    draw_ground_shadow(cv, 3, 45, 28, 30)

    # 2) Stout Flared Cast-Iron Pedestal Legs (left x=5..11, right x=36..42, y=19..29)
    for lx0, is_left in ((5, True), (36, False)):
        for y in range(19, 30):
            flare = 1 if y >= 27 else 0
            for x in range(lx0 - flare, lx0 + 7 + flare):
                if x in (lx0 - flare, lx0 + 6 + flare) or y == 29:
                    cv.set(x, y, R("boiler_soot", 0))
                elif x in (lx0 + 2, lx0 + 3, lx0 + 4) and 22 <= y <= 26:
                    # Arch cutout inside cast-iron A-frame leg
                    cv.set(x, y, R("boiler_soot", 1))
                else:
                    cv.set(x, y, R("gunmetal_blue", 7 if (is_left and x <= lx0 + 2) else (5 if x <= lx0 + 3 else 3)))
        # Floor anchor bolts
        cv.set(lx0, 28, R("pewter_zinc", 10))
        cv.set(lx0 + 6, 28, R("pewter_zinc", 8))

    # 3) Suspended Under-Bed Brass Shavings / Swarf Chip Tray (x=10..37, y=22..26)
    cv.stroke_rect(10, 22, 28, 5, R("boiler_soot", 0))
    cv.hline(11, 36, 22, R("gunmetal_blue", 7))
    for y in range(23, 26):
        for x in range(11, 37):
            cv.set(x, y, R("boiler_soot", 2 if y == 23 else 1))
    # Glittering curly golden-brass shavings & metal turnings piled under chuck/toolpost (x=15..29, y=22..25)
    shavings = [
        (16, 24, 10), (17, 23, 12), (18, 24, 9), (19, 23, 13), (20, 24, 11),
        (21, 22, 12), (21, 24, 8), (22, 23, 13), (23, 24, 10), (24, 23, 12),
        (25, 24, 9), (26, 23, 11), (27, 24, 8), (28, 24, 10),
    ]
    for sx, sy, si in shavings:
        cv.set(sx, sy, R("gilded_brass", si))

    # 4) Precision Steel Lathe Bed Ways & Threaded Brass Leadscrew (x=13..39, y=13..19)
    cv.hline(13, 39, 13, R("boiler_soot", 0))
    cv.hline(13, 39, 14, R("tarnished_silver", 12))  # Rear precision V-way top highlight
    cv.hline(13, 39, 15, R("gunmetal_blue", 5))      # Bed gap
    cv.hline(13, 39, 16, R("tarnished_silver", 13))  # Front precision V-way top highlight
    cv.hline(13, 39, 17, R("gunmetal_blue", 4))
    # Threaded horizontal brass leadscrew (y=18) with alternating pitch highlights
    for x in range(14, 38):
        cv.set(x, 18, R("gilded_brass", 12 if x % 2 == 0 else 6))
    cv.hline(13, 39, 19, R("boiler_soot", 0))

    # 5) Heavy Cast-Iron Left Headstock, Stepped Drive Pulley & Spinning Brass Chuck (x=2..19, y=5..19)
    # Left stepped brass/leather cone drive pulley protruding at x=2..5, y=8..16
    for y in range(8, 17):
        cv.set(2, y, R("boiler_soot", 0))
        cv.set(3, y, R("oiled_leather", 9 if y < 12 else 5))
        cv.set(4, y, R("gilded_brass", 11 if y < 12 else 7))

    # Headstock casting housing (x=5..14, y=6..19) with 3/4 top inspection cover
    cv.stroke_rect(5, 6, 10, 14, R("boiler_soot", 0))
    for y in range(7, 19):
        for x in range(6, 14):
            if y <= 8:
                # 3/4 top plane of headstock
                cv.set(x, y, R("cast_iron_olive", 9 if x < 11 else 7))
            else:
                cv.set(x, y, R("cast_iron_olive", 6 if x < 10 else 4))
    # Twin brass sight-feed oilers atop headstock (y=4..6) + gear-train badge
    for ox in (7, 11):
        cv.set(ox, 4, R("gilded_brass", 13))
        cv.set(ox, 5, R("aether_cyan", 10))
        cv.set(ox, 6, R("gilded_brass", 9))
    cv.fill_rect(8, 11, 4, 3, R("gilded_brass", 9))
    cv.set(9, 12, R("gilded_brass", 13))

    # Spinning 3-Jaw Cylindrical Brass Chuck (x=14..18, y=8..16) + Clamped Brass Gear Workpiece (x=18..20)
    for y in range(8, 17):
        for x in range(14, 18):
            if y in (8, 16):
                cv.set(x, y, R("gilded_brass", 4))
            elif y in (9, 10):
                cv.set(x, y, R("gilded_brass", 13 if x <= 15 else 11))
            elif y in (11, 12):
                cv.set(x, y, R("gilded_brass", 10))
            elif y in (13, 14):
                cv.set(x, y, R("gilded_brass", 7))
            else:
                cv.set(x, y, R("gilded_brass", 5))
    # Hardened silver chuck jaws at x=17..18
    for jy in (9, 12, 15):
        cv.set(17, jy, R("tarnished_silver", 13))
        cv.set(18, jy, R("tarnished_silver", 9))
    # Clamped golden gear blank being turned on spindle axis (x=18..20, y=10..14)
    for gy in range(10, 15):
        cv.set(19, gy, R("gilded_brass", 13 if gy <= 11 else (10 if gy <= 13 else 7)))
        cv.set(20, gy, R("gilded_brass", 11 if gy <= 12 else 6))

    # 6) Central Cutting Toolpost Carriage & Twin Brass Handwheels (x=21..29, y=9..21)
    # Cross-slide saddle & toolpost (x=21..28, y=9..17)
    cv.stroke_rect(22, 10, 7, 7, R("boiler_soot", 0))
    for y in range(11, 16):
        for x in range(23, 28):
            cv.set(x, y, R("gunmetal_blue", 8 if y <= 12 else 6))
    # Clamping bolt & hardened toolbit engaging the brass gear blank at (21, 12)
    cv.set(25, 9, R("gilded_brass", 12))
    cv.set(25, 10, R("gilded_brass", 9))
    cv.set(21, 12, R("tarnished_silver", 13))
    cv.set(22, 12, R("tarnished_silver", 10))
    cv.set(20, 11, R("white", 6))  # bright cutting glint!

    # Carriage front apron (x=22..28, y=17..20) with twin circular brass handwheels
    cv.fill_rect(22, 17, 7, 4, R("gunmetal_blue", 3))
    # Handwheel 1 (left apron feed wheel, cx=23, cy=19)
    for dx, dy, bi in (
        (-1, -1, 13), (0, -1, 12), (1, -1, 9),
        (-1, 0, 11), (0, 0, 6), (1, 0, 8),
        (-1, 1, 9), (0, 1, 7), (1, 1, 4),
    ):
        cv.set(23 + dx, 19 + dy, R("gilded_brass", bi))
    # Handwheel 2 (right cross-slide wheel, cx=27, cy=18)
    for dx, dy, bi in (
        (-1, -1, 13), (0, -1, 11), (1, -1, 8),
        (-1, 0, 11), (0, 0, 5), (1, 0, 7),
        (-1, 1, 8), (0, 1, 6), (1, 1, 3),
    ):
        cv.set(27 + dx, 18 + dy, R("gilded_brass", bi))

    # 7) Right Cast-Iron Tailstock, Tapered Live-Center Spindle & End Handwheel (x=31..45, y=8..18)
    # Tapered steel tailstock quill & live center pointing left toward workpiece (x=31..35, y=12)
    cv.set(31, 12, R("tarnished_silver", 13))
    cv.hline(32, 35, 12, R("tarnished_silver", 11))
    cv.hline(33, 35, 13, R("gunmetal_blue", 4))
    # Tailstock body (x=35..42, y=9..18)
    cv.stroke_rect(35, 9, 8, 9, R("boiler_soot", 0))
    for y in range(10, 17):
        for x in range(36, 42):
            cv.set(x, y, R("cast_iron_olive", 8 if y <= 11 else (6 if x < 39 else 4)))
    # Top brass quill-lock lever
    cv.set(38, 7, R("gilded_brass", 13))
    cv.set(38, 8, R("gilded_brass", 10))
    # Far-right vertical brass tailstock feed handwheel (x=43..45, y=9..15)
    for y in range(9, 16):
        bi = 13 if y <= 11 else (10 if y <= 13 else 6)
        cv.set(43, y, R("gilded_brass", bi))
        cv.set(44, y, R("gilded_brass", max(2, bi - 3)))
    cv.set(45, 12, R("gilded_brass", 12))  # protruding crank handle

    return cv.im


# ==============================================================================
# 9. sp-ogv2-in-parts-pigeonhole-shelf.png — 48x48 (3x3 wall)
# ==============================================================================
def build_parts_pigeonhole_shelf() -> Image.Image:
    """Tall dark walnut workshop shelving unit packed with labeled brass drawers,
    copper cog wheels, oil cans, glass jars, and wrenches.
    """
    cv = Canvas(48, 48)

    # 1) Grounded contact shadow & right 3/4 wall relief drop shadow
    draw_ground_shadow(cv, 2, 46, 45, 46)
    cv.vline(46, 5, 45, R("boiler_soot", 0))

    # 2) Tall Dark Walnut Workshop Shelving Carcass (x=2..45, y=3..45)
    cv.fill_rect(2, 3, 44, 43, R("darkwood", 0))

    # 3/4 Projecting Crown Cornice & Visible Top Dust-Ledge (x=1..46, y=3..6)
    cv.stroke_rect(1, 3, 45, 4, R("darkwood", 0))
    cv.hline(2, 44, 4, R("walnut_burl", 8))    # 3/4 top plane
    cv.hline(2, 44, 5, R("teak_varnish", 9))   # bright front cornice molding
    # Brass corner brackets on cornice
    for bx in (2, 3, 43, 44):
        cv.set(bx, 4, R("gilded_brass", 12 if bx < 20 else 8))
        cv.set(bx, 5, R("gilded_brass", 9 if bx < 20 else 6))

    # Small coiled copper tube & spare wooden parts box perched atop cornice (y=1..3)
    for cx, ci in ((9, 10), (10, 11), (11, 9), (12, 8), (13, 6)):
        cv.set(cx, 2, R("burnished_copper", ci))
        cv.set(cx, 3, R("burnished_copper", max(2, ci - 3)))
    cv.fill_rect(31, 1, 8, 3, R("darkwood", 0))
    cv.hline(32, 37, 1, R("teak_varnish", 8))
    cv.hline(32, 37, 2, R("walnut_burl", 6))
    cv.set(34, 2, R("gilded_brass", 12))

    # Outer vertical dark walnut stiles (x=2..4 and x=43..45, y=7..43)
    for y in range(7, 44):
        cv.set(3, y, R("walnut_burl", 6))
        cv.set(4, y, R("walnut_burl", 4))
        cv.set(43, y, R("walnut_burl", 5))
        cv.set(44, y, R("walnut_burl", 3))

    # Horizontal walnut shelf planks (y=16..17, y=26..27, y=34..35) + molded base plinth (y=42..45)
    for sy in (16, 26, 34):
        cv.hline(4, 43, sy, R("teak_varnish", 8))
        cv.hline(4, 43, sy + 1, R("darkwood", 1))
    cv.hline(2, 45, 42, R("teak_varnish", 7))
    cv.hline(3, 44, 43, R("walnut_burl", 5))
    cv.hline(3, 44, 44, R("walnut_burl", 3))

    # 3) TIER 1 (Top Cubbies, y=7..15): Copper Cog Wheels | Glass Jars | Brass Oil Cans
    # Recessed dark wood cubby backings + 2 vertical dividers at x=17..18 and x=30..31
    for y in range(7, 16):
        for x in range(5, 43):
            cv.set(x, y, R("darkwood", 0 if y == 7 else 1))
        cv.set(17, y, R("walnut_burl", 6))
        cv.set(18, y, R("darkwood", 0))
        cv.set(30, y, R("walnut_burl", 6))
        cv.set(31, y, R("darkwood", 0))

    # Bay 1A (x=5..16, y=7..15): Standing Copper & Brass Cog Wheels
    draw_spur_gear(cv, 9, 11, r=3, ramp="burnished_copper")
    draw_spur_gear(cv, 14, 12, r=2, ramp="gilded_brass")

    # Bay 1B (x=19..29, y=7..15): 3 Glowing Glass Specimen / Alchemical Oil Jars
    jars = [
        (20, "aether_cyan", 10),
        (23, "alchem_emerald", 9),
        (26, "gaslight_amber", 11),
    ]
    for jx, jramp, jhi in jars:
        # Brass screw lid (y=9)
        cv.hline(jx, jx + 2, 9, R("gilded_brass", 11))
        # Glass jar body (y=10..15)
        for jy in range(10, 16):
            cv.set(jx, jy, R("white", 6) if jy in (11, 12) else R(jramp, jhi))
            cv.set(jx + 1, jy, R(jramp, jhi - 2 if jy >= 11 else 4))
            cv.set(jx + 2, jy, R(jramp, max(2, jhi - 5)))

    # Bay 1C (x=32..42, y=7..15): Twin Long-Spout Brass & Copper Workshop Oil Cans
    # Oil can 1 (brass, x=33..36) with tall slender diagonal spout rising to (36, 8)
    cv.set(35, 8, R("gilded_brass", 13))
    cv.set(35, 9, R("gilded_brass", 12))
    cv.set(34, 10, R("gilded_brass", 11))
    cv.set(34, 11, R("gilded_brass", 11))
    for ox, oi in ((33, 12), (34, 10), (35, 8), (36, 5)):
        cv.set(ox, 13, R("gilded_brass", oi))
        cv.set(ox, 14, R("gilded_brass", oi))
        cv.set(ox, 15, R("gilded_brass", max(3, oi - 2)))
    cv.hline(34, 35, 12, R("gilded_brass", 11))
    cv.set(32, 13, R("gilded_brass", 9))  # thumb loop
    cv.set(32, 14, R("gilded_brass", 7))

    # Oil can 2 (burnished copper, x=38..41)
    cv.set(40, 9, R("burnished_copper", 11))
    cv.set(39, 10, R("burnished_copper", 10))
    cv.set(39, 11, R("burnished_copper", 9))
    for ox, oi in ((38, 11), (39, 9), (40, 7), (41, 4)):
        cv.set(ox, 13, R("burnished_copper", oi))
        cv.set(ox, 14, R("burnished_copper", oi))
        cv.set(ox, 15, R("burnished_copper", max(2, oi - 2)))
    cv.hline(39, 40, 12, R("burnished_copper", 10))

    # 4) TIER 2 (Middle Pigeonholes, y=18..25): Wrenches | Copper Coils | Pinions | Gauges
    for y in range(18, 26):
        for x in range(5, 43):
            cv.set(x, y, R("darkwood", 0 if y == 18 else 1))
        for dx in (14, 24, 33):
            cv.set(dx, y, R("walnut_burl", 6))
            cv.set(dx + 1, y, R("darkwood", 0))

    # Cubby 2A (x=5..13): Racked Steel & Brass Open-End Wrenches
    for wy, wramp in ((20, "tarnished_silver"), (23, "gilded_brass")):
        cv.hline(7, 11, wy, R(wramp, 11))
        cv.set(6, wy - 1, R(wramp, 12))
        cv.set(6, wy + 1, R(wramp, 9))
        cv.set(12, wy - 1, R(wramp, 10))
        cv.set(12, wy + 1, R(wramp, 7))

    # Cubby 2B (x=16..23): Twin Wound Copper Wire Spools
    for sx in (16, 20):
        cv.vline(sx, 20, 25, R("teak_varnish", 8))
        cv.vline(sx + 3, 20, 25, R("walnut_burl", 4))
        for sy in range(21, 25):
            cv.set(sx + 1, sy, R("burnished_copper", 11 if sy <= 22 else 8))
            cv.set(sx + 2, sy, R("burnished_copper", 9 if sy <= 22 else 6))

    # Cubby 2C (x=26..32): Stacked Brass Clockwork Pinion Rings & Bearings
    draw_spur_gear(cv, 29, 22, r=2, ramp="gilded_brass")

    # Cubby 2D (x=35..42): Spare Crimson Valve Wheel & Glass Capillary Tube
    draw_red_handwheel(cv, 37, 22, r=2, shadow=False)
    cv.vline(41, 19, 25, R("aether_cyan", 10))
    cv.set(41, 19, R("gilded_brass", 11))
    cv.set(41, 25, R("gilded_brass", 8))

    # 5) TIER 3 & TIER 4: 10 Labeled Brass & Walnut Pigeonhole Drawers (y=28..33 and y=36..41)
    # 5 columns across x=5..42 (each drawer 7px wide: 5..11, 13..19, 21..27, 29..35, 37..42)
    drawer_cols = [(5, 11), (13, 19), (21, 27), (29, 35), (37, 42)]

    # Row 3 (y=28..33): Brushed Gilded-Brass Parts Drawers with Parchment Index Labels
    for x0, x1 in drawer_cols:
        for y in range(28, 34):
            for x in range(x0, x1 + 1):
                if y == 28 or x == x0:
                    cv.set(x, y, R("gilded_brass", 11))
                elif y == 33 or x == x1:
                    cv.set(x, y, R("gilded_brass", 4))
                else:
                    cv.set(x, y, R("gilded_brass", 8 if x < (x0 + x1) // 2 else 7))
        mid = (x0 + x1) // 2
        # Crisp white/parchment index label card (y=29..30) + dark bronze knob (y=32)
        cv.hline(mid - 1, mid + 1, 29, R("parchment_linen", 13))
        cv.hline(mid - 1, mid + 1, 30, R("parchment_linen", 11))
        cv.set(mid, 32, R("darkwood", 1))

    # Row 4 (y=36..41): Rich Walnut Bin Drawers with Brass Label-Holder Pulls
    for x0, x1 in drawer_cols:
        for y in range(36, 42):
            for x in range(x0, x1 + 1):
                if y == 36 or x == x0:
                    cv.set(x, y, R("teak_varnish", 7))
                elif y == 41 or x == x1:
                    cv.set(x, y, R("darkwood", 1))
                else:
                    cv.set(x, y, R("walnut_burl", 5))
        mid = (x0 + x1) // 2
        cv.hline(mid - 1, mid + 1, 38, R("parchment_linen", 13))
        cv.hline(mid - 1, mid + 1, 39, R("gilded_brass", 11))

    return cv.im


# ==============================================================================
# 10. sp-ogv2-in-steam-turbine-dynamo.png — 64x48 (4x3 floor)
# ==============================================================================
def build_steam_turbine_dynamo() -> Image.Image:
    """Massive 4x3 steam-driven copper-coil electrical dynamo with twin flywheels,
    glowing cyan-amber commutator arc window, brass piping, and heavy steel plinth.
    """
    cv = Canvas(64, 48)

    # 1) Grounded floor contact shadow (x=2..61, y=44..46)
    draw_ground_shadow(cv, 2, 61, 44, 46)

    # 2) Heavy Beveled Steel & Cast-Iron Plinth Bedplate (x=2..61, y=31..45)
    # 3/4 top steel deck (y=31..38)
    for y in range(31, 39):
        inset = max(0, 33 - y)
        for x in range(2 + inset, 62 - inset):
            if x in (2 + inset, 61 - inset) or y == 31:
                cv.set(x, y, R("boiler_soot", 0))
            elif y == 38:
                # Crisp front bullnose steel bevel highlight
                cv.set(x, y, R("pewter_zinc", 9 if x < 38 else 7))
            else:
                recessed = (7 <= x <= 56) and (33 <= y <= 36)
                if recessed:
                    cv.set(x, y, R("boiler_soot", 2 if (x + y) % 3 == 0 else 1))
                else:
                    cv.set(x, y, R("gunmetal_blue", 7 if x < 34 else 5))

    # Front riveted cast-iron plinth skirt (y=39..44) with brass corner bumpers & builder plate
    for y in range(39, 45):
        for x in range(2, 62):
            if x in (2, 61) or y == 44:
                cv.set(x, y, R("boiler_soot", 0))
            elif x in (3, 4, 5, 58, 59, 60):
                b = 10 if x < 32 else 6
                cv.set(x, y, R("gilded_brass", b if y <= 41 else max(2, b - 3)))
            else:
                cv.set(x, y, R("gunmetal_blue", 5 if y == 39 else (3 if y <= 41 else 2)))
    for rx in range(9, 56, 6):
        cv.set(rx, 40, R("tarnished_silver", 11))
    # Brass builder nameplate at center front of plinth (x=27..36, y=40..42)
    cv.stroke_rect(27, 40, 10, 3, R("antique_bronze", 3))
    cv.hline(28, 35, 41, R("gilded_brass", 11))

    # Helper: 3/4 Foreshortened Spoked Cast-Iron & Brass-Rimmed Flywheel
    def draw_flywheel_34(x_left: int, cy: float = 22.5, is_left_side: bool = True) -> None:
        rx = 4.2
        ry = 12.2
        # Thickness = 3px extruded right: front face centered at cx = x_left + 4.5, tread x+1..x+3
        cx_f = x_left + 4.5
        # Draw dark outer rim tread extrusion first (dx_ext = 2, 1)
        for ext in (2, 1):
            for y in range(9, 36):
                for x in range(x_left, x_left + 12):
                    d = math.hypot(((x - ext) + 0.5 - cx_f) / rx, (y + 0.5 - cy) / ry)
                    if 0.78 <= d <= 1.03:
                        lit = (y < cy - 3)
                        cv.set(x, y, R("gilded_brass", 8 if lit else 3))

        # Front 3/4 elliptical spoked wheel face
        for y in range(9, 36):
            for x in range(x_left, x_left + 10):
                dx = (x + 0.5 - cx_f) / rx
                dy = (y + 0.5 - cy) / ry
                d = math.hypot(dx, dy)
                if d > 1.03:
                    continue
                ang = math.atan2(dy, dx)
                spoke = any(abs(((ang - k * math.pi / 3.0 + math.pi) % (2 * math.pi)) - math.pi) < 0.24 for k in range(6))
                top_left = (-0.6 * dx - 0.8 * dy)
                if d >= 0.88:
                    # Polished brass outer flywheel rim
                    bi = 13 if top_left > 0.35 else (10 if top_left > -0.1 else 5)
                    cv.set(x, y, R("gilded_brass", bi))
                elif d >= 0.74:
                    # Machined steel inner rim flange
                    si = 12 if top_left > 0.2 else (8 if top_left > -0.2 else 4)
                    cv.set(x, y, R("tarnished_silver", si))
                elif d <= 0.30:
                    # Heavy brass axle hub
                    cv.set(x, y, R("gilded_brass", 12 if top_left > 0 else 7))
                elif spoke:
                    cv.set(x, y, R("gunmetal_blue", 8 if top_left > 0 else 5))
                else:
                    # Dark recessed wheel dish between spokes
                    cv.set(x, y, R("boiler_soot", 1))

        # Bolted cast-iron pillow-block bearing pedestal anchoring axle to plinth (y=24..36)
        px0 = int(round(cx_f)) - 2
        for py in range(24, 37):
            for px in range(px0, px0 + 5):
                if px in (px0, px0 + 4) or py == 36:
                    cv.set(px, py, R("boiler_soot", 0))
                else:
                    cv.set(px, py, R("gunmetal_blue", 8 if (is_left_side and px == px0 + 1) else 5))
        cv.set(px0 + 2, 22, R("tarnished_silver", 13))  # gleaming steel axle end
        cv.set(px0 + 2, 23, R("gilded_brass", 11))

    # 3) Draw Right Flywheel (behind/flanking right side, x=49..60), Mainshaft, Central Stator & Commutator, then Left Flywheel
    # Central horizontal polished steel mainshaft spanning x=10..54 at y=21..24
    draw_pipe_h(cv, 10, 54, 21, 4, "tarnished_silver")

    # 4) Massive Wound-Copper Stator Drum & Cast-Iron Yoke (x=17..37, y=9..36)
    for y in range(9, 37):
        # 3/4 cylindrical curvature: slightly narrower at top/bottom (y=9..12, y=34..36)
        dy_norm = (y - 22.5) / 13.5
        top_lit = -dy_norm  # +1.0 at top -> -1.0 at bottom
        inset = 1 if abs(dy_norm) > 0.82 else 0
        for x in range(17 + inset, 38 - inset):
            if y in (9, 36) or x == 17 + inset:
                cv.set(x, y, R("boiler_soot", 0))
                continue
            if x == 37 - inset:
                cv.set(x, y, R("boiler_soot", 0))
                continue

            # Heavy cast-iron end yokes (x=18..19, x=35..36) & central retaining rib (x=27)
            if x in (18, 19, 27, 35, 36):
                gi = 10 if top_lit > 0.45 else (8 if top_lit > 0.05 else (5 if top_lit > -0.4 else 3))
                if x in (19, 36) and (y % 4 == 1):
                    cv.set(x, y, R("gilded_brass", 12 if top_lit > -0.2 else 7))
                else:
                    cv.set(x, y, R("gunmetal_blue", gi))
            else:
                # Tightly wound vertical burnished-copper electromagnetic field coils!
                strand = (x % 2 == 0)
                if top_lit > 0.52:
                    ci = 11 if strand else 9
                elif top_lit > 0.15:
                    ci = 10 if strand else 8
                elif top_lit > -0.25:
                    ci = 8 if strand else 6
                elif top_lit > -0.60:
                    ci = 5 if strand else 4
                else:
                    ci = 3 if strand else 2
                # Horizontal brass coil-binding straps at y=16 and y=28
                if y in (16, 28):
                    cv.set(x, y, R("gilded_brass", 12 if top_lit > 0 else 8))
                else:
                    cv.set(x, y, R("burnished_copper", ci))

    # 5) Armored Commutator Cage & Glowing Cyan-Amber Arc Window (x=37..49, y=12..35)
    for y in range(12, 36):
        dy_norm = (y - 23.5) / 12.0
        top_lit = -dy_norm
        for x in range(37, 50):
            if y in (12, 35) or x in (37, 49):
                cv.set(x, y, R("boiler_soot", 0))
            else:
                gi = 9 if top_lit > 0.4 else (6 if top_lit > -0.15 else 3)
                cv.set(x, y, R("gunmetal_blue", gi))

    #Arched Brass-framed commutator inspection window (x=39..47, y=15..29)
    for wy in range(15, 30):
        for wx in range(39, 48):
            if wy == 15 and wx in (39, 47):
                continue
            is_border = (wx in (39, 47)) or (wy == 29) or (wy == 15) or (wy == 16 and wx in (40, 46))
            if is_border:
                cv.set(wx, wy, R("gilded_brass", 12 if (wx <= 43 and wy <= 21) else 8))
            else:
                # Glowing cyan-amber electrical commutator arc sparks & spinning copper segments!
                d_arc = math.hypot(wx - 43.0, wy - 22.0)
                if d_arc < 1.5:
                    c = R("white", 6)
                elif d_arc < 2.6:
                    c = R("aether_cyan", 11) if ((wx + wy) % 2 == 0) else R("gaslight_amber", 13)
                elif d_arc < 3.7:
                    c = R("aether_cyan", 9) if (wy < 22) else R("furnace_ember", 9)
                elif wy in (19, 25):
                    c = R("gaslight_amber", 11) if wx in (41, 45) else R("burnished_copper", 8)
                else:
                    c = R("prussian_iron", 3)
                cv.set(wx, wy, c)
    # Cyan-amber radiosity glint on bottom brass sill of arc window & plinth below
    cv.hline(40, 46, 29, R("aether_cyan", 10))
    cv.hline(40, 43, 35, R("aether_cyan", 6))
    cv.hline(44, 46, 35, R("gas_wash_amber", 7))

    # Draw Right Flywheel (x=49..60) & Left Flywheel (x=4..15)
    draw_flywheel_34(49, cy=22.5, is_left_side=False)
    draw_flywheel_34(4, cy=22.5, is_left_side=True)

    # 6) Overhead Brass Steam Admission Piping, Pressure Gauge, Red Throttle & Porcelain Insulators (y=2..12)
    # Overhead brass crossover pipe from steam chest (x=21) to turbine manifold (x=35)
    draw_pipe_v(cv, 21, 4, 10, 3, "gilded_brass")
    draw_pipe_v(cv, 32, 4, 10, 3, "gilded_brass")
    draw_pipe_h(cv, 21, 34, 3, 3, "burnished_copper")
    draw_flange_v(cv, 22, 9, 2, "gilded_brass")
    draw_flange_v(cv, 33, 9, 2, "gilded_brass")
    # Miniature pressure dial (cx=27, cy=6) & red steam admission wheel (cx=18, cy=7)
    draw_gauge_dial(cv, 27, 6, radius=2.6, needle_dx=1, needle_dy=-1, glow=True, shadow=True)
    draw_red_handwheel(cv, 18, 7, r=2, shadow=True)

    # Twin Ribbed Porcelain High-Voltage Insulators & Copper Busbars atop Commutator (x=40..46, y=5..12)
    for ix in (40, 45):
        for iy in range(6, 12):
            rib = (iy % 2 == 0)
            cv.set(ix, iy, R("white", 6) if rib else R("aether_cyan", 8))
            cv.set(ix + 1, iy, R("coolwhite", 4) if rib else R("prussian_iron", 5))
        cv.set(ix, 5, R("gilded_brass", 13))
        cv.set(ix + 1, 5, R("burnished_copper", 9))
    cv.hline(41, 45, 5, R("burnished_copper", 10))

    return cv.im


# ==============================================================================
# 11. sp-ogv2-in-tool-pegboard-cabinet.png — 32x48 (2x3 wall)
# ==============================================================================
def build_tool_pegboard_cabinet() -> Image.Image:
    """Oak & iron wall tool cabinet with neatly racked brass wrenches, hammers,
    calipers above a lower 2-door riveted storage cupboard.
    """
    cv = Canvas(32, 48)

    # 1) Grounded floor shadow & right 3/4 wall relief drop shadow
    draw_ground_shadow(cv, 2, 29, 45, 46)
    cv.vline(29, 5, 45, R("boiler_soot", 0))

    # 2) Upper Framed Oak & Iron Tool Pegboard Section (x=2..28, y=2..27)
    cv.fill_rect(2, 2, 27, 26, R("darkwood", 0))
    # 3/4 Projecting Oak & Riveted-Iron Top Cornice (x=1..29, y=2..5)
    cv.stroke_rect(1, 2, 28, 4, R("darkwood", 0))
    cv.hline(2, 27, 3, R("teak_varnish", 9))
    cv.hline(2, 27, 4, R("teak_varnish", 7))
    # Riveted iron corner gussets on top cornice
    for gx in (2, 3, 26, 27):
        cv.set(gx, 3, R("gunmetal_blue", 8 if gx < 16 else 5))
        cv.set(gx, 4, R("gunmetal_blue", 6 if gx < 16 else 4))
    cv.set(3, 3, R("gilded_brass", 13))
    cv.set(26, 3, R("gilded_brass", 10))

    # Oak vertical side stiles (x=2..3 and x=27..28, y=6..27)
    for y in range(6, 28):
        cv.set(2, y, R("darkwood", 0))
        cv.set(3, y, R("teak_varnish", 7))
        cv.set(27, y, R("walnut_burl", 5))
        cv.set(28, y, R("darkwood", 0))

    # Recessed perforated warm-oak pegboard backing (x=4..26, y=6..26)
    for y in range(6, 27):
        for x in range(4, 27):
            if y == 6 or x == 4:
                # 3/4 frame overhang shadow onto pegboard
                cv.set(x, y, R("darkwood", 1))
            elif (x % 3 == 0) and (y % 3 == 1):
                cv.set(x, y, R("darkwood", 1))  # crisp peg hole matrix
            else:
                cv.set(x, y, R("oiled_leather", 6 if (x + y) % 5 != 0 else 5))

    # Neatly Racked Workshop Tools on Pegboard (drawn with 1px drop shadow!)
    def set_tool(tx: int, ty: int, col: RGBA) -> None:
        if 5 <= tx <= 25 and 7 <= ty <= 25:
            if ty + 1 <= 26 and tx + 1 <= 26:
                cv.set(tx + 1, ty + 1, R("darkwood", 1))
        cv.set(tx, ty, col)

    # Tool A: 2 Graduated Vertical Brass Spanner Wrenches on left (x=5..10, y=8..23)
    # Large brass open-end wrench (x=6, y=8..22 with C-jaws at top & bottom)
    w1 = [
        (5, 8, 13), (7, 8, 11),
        (5, 9, 12), (6, 9, 11), (7, 9, 9),
        (6, 10, 12), (6, 11, 12), (6, 12, 11), (6, 13, 11), (6, 14, 10),
        (6, 15, 10), (6, 16, 10), (6, 17, 9), (6, 18, 9), (6, 19, 9),
        (5, 20, 11), (6, 20, 9), (7, 20, 7),
        (5, 21, 10), (7, 21, 7),
    ]
    # Medium brass wrench (x=10, y=9..20)
    w2 = [
        (9, 9, 13), (11, 9, 10),
        (9, 10, 11), (10, 10, 10), (11, 10, 8),
        (10, 11, 12), (10, 12, 11), (10, 13, 11), (10, 14, 10), (10, 15, 10), (10, 16, 9), (10, 17, 9),
        (9, 18, 10), (10, 18, 8), (11, 18, 7),
        (9, 19, 9), (11, 19, 6),
    ]
    for tx, ty, bi in w1 + w2:
        set_tool(tx, ty, R("gilded_brass", bi))

    # Tool B: Machinist Cross-Peen Hammer in center (x=13..17, y=8..23)
    # Hickory handle first, then steel hammer head
    for hy in range(11, 24):
        set_tool(15, hy, R("teak_varnish", 10 if hy < 18 else 8))
    hammer_head = [
        (13, 8, 13), (14, 8, 12), (15, 8, 11), (16, 8, 9),
        (13, 9, 12), (14, 9, 10), (15, 9, 9), (16, 9, 8), (17, 9, 7),
        (13, 10, 9), (14, 10, 7), (15, 10, 8), (16, 10, 5),
    ]
    for tx, ty, si in hammer_head:
        set_tool(tx, ty, R("tarnished_silver", si))

    # Tool C: Curved Brass Outside Calipers on right (x=18..25, y=8..18) with open teardrop gap
    calipers = [
        (21, 8, 13), (22, 8, 10),
        (21, 9, 11), (22, 9, 8),
        # Left bowed jaw (x=18..20)
        (20, 10, 12), (19, 11, 12), (18, 12, 11), (18, 13, 11), (19, 14, 10), (19, 15, 10), (20, 16, 12),
        # Right bowed jaw (x=23..25)
        (23, 10, 10), (24, 11, 9), (25, 12, 9), (25, 13, 8), (24, 14, 8), (24, 15, 8), (23, 16, 10),
    ]
    for tx, ty, bi in calipers:
        set_tool(tx, ty, R("gilded_brass", bi))

    # Tool D: Horizontal Crimson-Handled Screwdriver racked along bottom of pegboard (x=18..25, y=22..23)
    for sx in range(18, 22):
        set_tool(sx, 22, R("tarnished_silver", 12))
    for sx in range(22, 26):
        set_tool(sx, 22, R("crimson_enamel", 9))
        set_tool(sx, 23, R("crimson_enamel", 6))

    # 3) Middle Projecting 3/4 Oak Counter Ledge (x=1..29, y=27..30)
    cv.stroke_rect(1, 27, 28, 4, R("darkwood", 0))
    cv.hline(2, 27, 28, R("teak_varnish", 8))
    cv.hline(2, 27, 29, R("teak_varnish", 10))  # bright 3/4 bullnose edge
    # Small brass oil can & red rag resting on left side of counter ledge (x=4..8, y=25..28)
    cv.fill_rect(5, 26, 3, 2, R("gilded_brass", 10))
    cv.set(6, 25, R("gilded_brass", 13))

    # 4) Lower 2-Door Riveted Iron & Oak Storage Cupboard (x=2..28, y=31..45)
    cv.fill_rect(2, 31, 27, 15, R("boiler_soot", 0))
    # Outer riveted iron frame stiles & rails
    cv.hline(3, 27, 31, R("gunmetal_blue", 6))
    cv.hline(3, 27, 43, R("gunmetal_blue", 4))
    cv.hline(2, 28, 44, R("gunmetal_blue", 3))  # kickplate plinth
    cv.vline(3, 31, 43, R("gunmetal_blue", 7))
    cv.vline(27, 31, 43, R("gunmetal_blue", 4))

    # Twin Recessed Riveted Cupboard Doors: Left (x=4..14, y=32..42) & Right (x=16..26, y=32..42)
    for x0, x1, is_left in ((4, 14, True), (16, 26, False)):
        for y in range(32, 43):
            for x in range(x0, x1 + 1):
                if x == x0 or y == 32:
                    cv.set(x, y, R("gunmetal_blue", 8 if is_left else 7))
                elif x == x1 or y == 42:
                    cv.set(x, y, R("boiler_soot", 1))
                elif (x0 + 2 <= x <= x1 - 2) and (34 <= y <= 40):
                    # Inset dark walnut/crimson workshop panel inside riveted iron door frame
                    cv.set(x, y, R("walnut_burl", 5 if (x < (x0 + x1) // 2) else 4))
                else:
                    cv.set(x, y, R("gunmetal_blue", 5 if is_left else 4))
        # Corner rivets on each iron cupboard door
        for rx, ry in ((x0 + 1, 33), (x1 - 1, 33), (x0 + 1, 41), (x1 - 1, 41)):
            cv.set(rx, ry, R("pewter_zinc", 11 if is_left else 9))
        # External iron barrel hinges on outer door edges
        hx = x0 if is_left else x1
        for hy in (34, 40):
            cv.set(hx, hy, R("gilded_brass", 10 if is_left else 7))

    # Twin vertical gilded-brass door handles flanking center seam (x=13 and x=17, y=35..39)
    for hy in range(35, 40):
        cv.set(13, hy, R("gilded_brass", 13 if hy <= 37 else 10))
        cv.set(17, hy, R("gilded_brass", 12 if hy <= 37 else 9))

    return cv.im


# ==============================================================================
# 12. sp-ogv2-in-valve-control-desk.png — 48x32 (3x2 floor)
# ==============================================================================
def build_valve_control_desk() -> Image.Image:
    """Angled iron & brass steam-room control console with glowing pressure dials,
    brass throttle levers, red wheel valve, and copper conduit legs.
    """
    cv = Canvas(48, 32)

    # 1) Grounded floor contact shadow (x=3..44, y=28..30)
    draw_ground_shadow(cv, 3, 44, 28, 30)

    # 2) Stout Riveted Iron Stanchions & Curved Copper Conduit Pipe Legs (y=20..29)
    # Outer riveted cast-iron side stanchions (x=5..8 and x=39..42, y=20..29)
    for lx0, is_left in ((5, True), (39, False)):
        for y in range(20, 30):
            for x in range(lx0, lx0 + 4):
                if x in (lx0, lx0 + 3) or y == 29:
                    cv.set(x, y, R("boiler_soot", 0))
                else:
                    cv.set(x, y, R("gunmetal_blue", 7 if (is_left and x == lx0 + 1) else 4))
        cv.set(lx0 + 1, 24, R("pewter_zinc", 10))
        cv.set(lx0 + 1, 28, R("gilded_brass", 10 if is_left else 7))
        cv.set(lx0 + 2, 28, R("gilded_brass", 7 if is_left else 5))

    # Horizontal iron structural cross-brace behind conduit pipes (y=25..26)
    cv.hline(8, 39, 25, R("gunmetal_blue", 4))
    cv.hline(8, 39, 26, R("boiler_soot", 0))

    # 4 Gleaming Burnished-Copper Steam/Telemetry Conduit Legs with Brass Floor Unions (y=21..29)
    for cx in (12, 19, 28, 35):
        draw_pipe_v(cv, cx - 1, 21, 28, 3, "burnished_copper")
        draw_flange_v(cv, cx, 27, 2, "gilded_brass")

    # 3) Angled Iron & Brass Steam-Room Control Console Body (x=3..44, y=4..21)
    # 3a) 3/4 Top Hood Cap of Instrument Console (x=4..43, y=4..6)
    cv.stroke_rect(4, 4, 40, 3, R("boiler_soot", 0))
    cv.hline(5, 42, 5, R("gunmetal_blue", 9))
    cv.hline(5, 42, 6, R("gilded_brass", 11))  # brass brow molding
    for rx in (6, 16, 24, 32, 41):
        cv.set(rx, 5, R("pewter_zinc", 12))

    # 3b) Sloped Upper Instrument Panel (x=4..43, y=7..15)
    cv.stroke_rect(4, 7, 40, 9, R("boiler_soot", 0))
    for y in range(7, 15):
        for x in range(5, 43):
            if x in (5, 42):
                cv.set(x, y, R("gilded_brass", 10 if x == 5 else 6))
            else:
                cv.set(x, y, R("gunmetal_blue", 3 if y < 12 else 2))

    # 3 Glowing Pressure Dials Recessed on Sloped Panel (cy=11, cx=11, 20, 29)
    dial_specs = [(11, -1, -1), (20, 1, -1), (29, 2, 0)]
    for dcx, ndx, ndy in dial_specs:
        draw_gauge_dial(cv, dcx, 11, radius=3.3, needle_dx=ndx, needle_dy=ndy, glow=True, shadow=True)

    # Right-Side Glowing Cyan Steam-Flow Sight Tube & Indicator Lamps (x=35..41, y=8..14)
    cv.stroke_rect(35, 8, 4, 6, R("gilded_brass", 9))
    for sy in range(9, 13):
        cv.set(36, sy, R("white", 6) if sy == 10 else R("aether_cyan", 11))
        cv.set(37, sy, R("aether_cyan", 8))
    # Emerald "OK" & Crimson "PRESSURE" jewel pilot lamps at x=40
    cv.set(40, 9, R("alchem_emerald", 10))
    cv.set(40, 10, R("alchem_emerald", 6))
    cv.set(40, 12, R("crimson_enamel", 10))
    cv.set(40, 13, R("crimson_enamel", 6))

    # 3c) Lower Projecting 3/4 Control Desk Deck (x=3..44, y=15..21)
    cv.stroke_rect(3, 15, 42, 7, R("boiler_soot", 0))
    for y in range(16, 20):
        for x in range(4, 44):
            if x in (4, 43):
                cv.set(x, y, R("gilded_brass", 11 if x == 4 else 6))
            elif y == 19:
                # Crisp 1px front gilded-brass bullnose rail
                cv.set(x, y, R("gilded_brass", 12 if x < 26 else 9))
            else:
                cv.set(x, y, R("gunmetal_blue", 6 if x < 26 else 5))
    # Riveted front console apron (y=20)
    for x in range(4, 44):
        cv.set(x, 20, R("pewter_zinc", 10) if (x % 6 == 2) else R("gunmetal_blue", 3))

    # 4) 3 Quadrant-Slotted Brass Throttle Levers on Left/Center of Deck (x=8..27, y=13..18)
    levers = [
        (10, -1, "crimson_enamel"),  # pushed forward-left
        (17, 0, "crimson_enamel"),   # vertical neutral
        (24, 1, "darkwood"),         # pulled back-right
    ]
    for lcx, tilt, grip_ramp in levers:
        # Slotted brass quadrant plate on horizontal deck (y=16..18)
        for qx in range(lcx - 1, lcx + 2):
            cv.set(qx, 16, R("gilded_brass", 9))
            cv.set(qx, 17, R("gilded_brass", 11))
            cv.set(qx, 18, R("gilded_brass", 7))
        cv.vline(lcx, 16, 18, R("boiler_soot", 0))  # lever slot
        # Gleaming brass lever stalk rising from slot (y=14..17)
        cv.set(lcx, 17, R("gilded_brass", 11))
        cv.set(lcx + (tilt if tilt > 0 else 0), 16, R("gilded_brass", 12))
        cv.set(lcx + tilt, 15, R("gilded_brass", 13))
        # Spherical throttle knob at top (y=13..14)
        kx = lcx + tilt
        if grip_ramp == "crimson_enamel":
            cv.set(kx, 13, R("crimson_enamel", 10))
            cv.set(kx + 1, 13, R("crimson_enamel", 7))
            cv.set(kx, 14, R("crimson_enamel", 8))
            cv.set(kx + 1, 14, R("crimson_enamel", 4))
        else:
            cv.set(kx, 13, R("teak_varnish", 9))
            cv.set(kx + 1, 13, R("walnut_burl", 6))
            cv.set(kx, 14, R("walnut_burl", 5))
            cv.set(kx + 1, 14, R("darkwood", 1))

    # 5) Prominent Red-Enameled Spoked Iron Main-Steam Wheel Valve on Right Deck (cx=36, cy=17)
    # Angled brass valve bonnet base on deck
    cv.fill_rect(35, 16, 3, 3, R("gilded_brass", 8))
    draw_red_handwheel(cv, 36, 17, r=3, shadow=True)

    return cv.im


SPRITE_BUILDERS = [
    ("sp-ogv2-in-automaton-assembly-frame.png", build_automaton_assembly_frame, 32, 48),
    ("sp-ogv2-in-blueprint-drafting-table.png", build_blueprint_drafting_table, 48, 32),
    ("sp-ogv2-in-boiler-furnace-core.png", build_boiler_furnace_core, 48, 48),
    ("sp-ogv2-in-brass-pressure-manifold.png", build_brass_pressure_manifold, 48, 32),
    ("sp-ogv2-in-clockmaker-workbench.png", build_clockmaker_workbench, 48, 32),
    ("sp-ogv2-in-coal-hopper-bin.png", build_coal_hopper_bin, 32, 32),
    ("sp-ogv2-in-copper-condenser-vat.png", build_copper_condenser_vat, 32, 48),
    ("sp-ogv2-in-gear-lathe-machine.png", build_gear_lathe_machine, 48, 32),
    ("sp-ogv2-in-parts-pigeonhole-shelf.png", build_parts_pigeonhole_shelf, 48, 48),
    ("sp-ogv2-in-steam-turbine-dynamo.png", build_steam_turbine_dynamo, 64, 48),
    ("sp-ogv2-in-tool-pegboard-cabinet.png", build_tool_pegboard_cabinet, 32, 48),
    ("sp-ogv2-in-valve-control-desk.png", build_valve_control_desk, 48, 32),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Palette: {PALETTE_PATH} ({len(ALLOWED_RGB)} locked colors)")
    print(f"Output : {OUT_DIR}\n")
    for filename, builder, exp_w, exp_h in SPRITE_BUILDERS:
        im = builder()
        if im.size != (exp_w, exp_h):
            raise RuntimeError(f"Dimension mismatch for {filename}: got {im.size}, expected {(exp_w, exp_h)}")
        rep = save_and_verify(im, filename, OUT_DIR)
        print(
            f"{filename:42s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} | "
            f"sha256={rep.pixel_sha256}"
        )


if __name__ == "__main__":
    main()
