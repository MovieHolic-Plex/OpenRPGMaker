#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b02.

Generates 10 crisp 3/4 top-down 16-bit cyberpunk club, cyber bar, DJ booth & VIP lounge
pixel-art sprites strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(`pv=0`, `av=0`, `pure_black=0`) plus a 5x2 `preview_4x.png` contact sheet (4x NEAREST + 1x inset).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    seq = RAMPS[ramp]
    return seq[max(0, min(len(seq) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def stroke_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col_tl: RGBA,
        col_br: RGBA | None = None,
    ) -> None:
        if col_br is None:
            col_br = col_tl
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        inside: set[tuple[int, int]] = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        for x, y in inside:
            if any((x + dx, y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                col = col_tl if (x - cx) + (y - cy) <= 0 else col_br
                self.set(x, y, col)

    def outline_silhouette(self, tl_col: RGBA, br_col: RGBA) -> None:
        """Apply crisp 1px directional dark-indigo outline inside/around transparent edges if requested."""
        opaque = {(x, y) for y in range(self.h) for x in range(self.w) if self.px[y][x][3] == 255}
        if not opaque:
            return
        cx = sum(x for x, _ in opaque) / len(opaque)
        cy = sum(y for _, y in opaque) / len(opaque)
        to_set: list[tuple[int, int, RGBA]] = []
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in opaque:
                    continue
                if any((x + dx, y + dy) in opaque for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    col = tl_col if (x - cx) + (y - cy) < 0 else br_col
                    to_set.append((x, y, col))
        for x, y, col in to_set:
            self.set(x, y, col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        return im

    def save(self, path: Path) -> Image.Image:
        im = self.to_image()
        im.save(path)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w01-bar-main.png (64x32, 4x2, Class A)
#    Curved glossy dark bar counter rimmed with cyan underglow, cocktail shaker, and synth liquor taps.
# ---------------------------------------------------------------------------
def gen_bar_main() -> Canvas:
    cv = Canvas(64, 32)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    def inset_for_x(x: int) -> int:
        # Smooth curved front corners at left (x=3..8) and right (x=55..60)
        if x < 3 or x > 60:
            return 99
        d = min(x - 3, 60 - x)
        if d == 0:
            return 4
        if d == 1:
            return 2
        if d == 2:
            return 1
        return 0

    # Counter top slab (3/4 top face: y=5..15) + Front curved apron (y=16..29)
    for x in range(3, 61):
        ins = inset_for_x(x)
        y_top = 5 + (1 if ins >= 2 else 0)
        y_lip = 15 - ins
        y_bot = 29 - (ins // 2)

        # Outer top-back outline
        cv.set(x, y_top - 1, out_tl if x < 36 else out_br)

        # Top surface fill: glossy dark cyber-glass & slate
        for y in range(y_top, y_lip):
            if y <= y_top + 2 and 7 <= x <= 56:
                # Bartender recessed drip-rail
                base = C("kuro", 1) if (x + y) % 2 == 0 else C("steel", 1)
            else:
                # Glossy obsidian-cyan bar counter surface with diagonal specular streaks
                diag = (x - 2 * y) % 19
                if diag in (0, 1):
                    base = C("glass", 4) if x < 42 else C("glass", 3)
                elif diag == 2:
                    base = C("glass", 2)
                else:
                    base = C("glass", 1) if x < 32 else C("glass", 0)
            cv.set(x, y, base)

        # Front counter lip: bright cyan LED edge + chrome trim
        cv.set(x, y_lip - 1, C("steel", 4) if x < 34 else C("steel", 3))
        cv.set(x, y_lip, C("glass", 6) if 10 <= x <= 26 else (C("teal", 5) if x < 48 else C("teal", 4)))

        # Under-lip shadow
        cv.set(x, y_lip + 1, C("kuro", 0))

        # Front vertical fluted armor apron
        for y in range(y_lip + 2, y_bot - 1):
            is_left = x < 32
            rib = (x - 3) % 6
            if rib == 0:
                col = C("kuro", 3) if is_left else C("kuro", 2)
            elif rib in (1, 2):
                col = C("kuro", 2) if is_left else C("kuro", 1)
            elif rib == 5:
                col = C("kuro", 0)
            else:
                col = C("kuro", 1)

            # Mid-apron twin neon accent band (magenta + electric cyan-blue)
            rel_y = y - (y_lip + 2)
            if rel_y == 3 and 6 <= x <= 57 and x not in (21, 22, 41, 42):
                col = C("pink", 5) if 12 <= x <= 38 else C("pink", 4)
            elif rel_y == 4 and 6 <= x <= 57 and x not in (21, 22, 41, 42):
                col = C("pink", 2)
            elif rel_y == 6 and 8 <= x <= 55 and x not in (21, 22, 41, 42):
                col = C("teal", 4) if x < 40 else C("teal", 3)
            cv.set(x, y, col)

        # Recessed kickplate + luminous cyan floor underglow + crisp dark base rim
        cv.set(x, y_bot - 2, C("kuro", 0))
        glow = C("glass", 6) if (14 <= x <= 24 or 38 <= x <= 46) else (C("teal", 5) if 8 <= x <= 55 else C("teal", 3))
        cv.set(x, y_bot - 1, glow)
        cv.set(x, y_bot, C("teal", 2) if 6 <= x <= 57 else out_br)

    # Left & right vertical outer outlines
    cv.vline(2, 6, 27, out_tl)
    cv.vline(61, 6, 27, out_br)

    # --- Prop 1: Triple Synth-Liquor Tap Tower (x=13..25, y=1..9) ---
    # Chrome bridge base on counter
    cv.fill_rect(13, 7, 25, 9, C("steel", 2))
    cv.hline(13, 25, 7, C("steel", 5))
    cv.stroke_rect(12, 6, 26, 9, out_tl)
    tap_specs = [
        (15, C("teal", 5), C("teal", 3)),
        (19, C("pink", 5), C("pink", 3)),
        (23, C("orange", 5), C("orange", 3)),
    ]
    for tx, hi_c, lo_c in tap_specs:
        # Glowing cylindrical dose column
        cv.fill_rect(tx - 1, 2, tx + 1, 6, lo_c)
        cv.vline(tx - 1, 2, 6, hi_c)
        cv.set(tx - 1, 2, C("white", 6))
        # Top cap & outline
        cv.hline(tx - 1, tx + 1, 1, C("steel", 5))
        cv.vline(tx - 2, 2, 6, out_tl)
        cv.vline(tx + 2, 2, 6, out_br)
        # Forward chrome tap spout & pull lever
        cv.set(tx, 7, C("steel", 6))
        cv.set(tx, 8, C("white", 6))

    # --- Prop 2: Chrome Cocktail Shaker & Jigger (x=34..40, y=3..11) ---
    cv.fill_rect(34, 5, 37, 11, C("steel", 3))
    cv.vline(34, 5, 11, out_tl)
    cv.vline(35, 5, 11, C("steel", 6))
    cv.vline(36, 5, 11, C("steel", 4))
    cv.vline(37, 5, 11, out_br)
    cv.hline(35, 36, 4, C("steel", 5))
    cv.set(35, 3, C("white", 6))
    cv.set(36, 3, out_br)
    cv.hline(34, 37, 7, C("teal", 4))  # glowing shaker seal ring
    cv.hline(34, 37, 11, out_br)
    # Jigger cup beside shaker
    cv.fill_rect(39, 8, 40, 10, C("steel", 5))
    cv.set(39, 8, C("white", 6))
    cv.set(41, 9, out_br)

    # --- Prop 3: Two Glowing Synth Cocktail Glasses (x=45..54, y=5..11) ---
    # Magenta Martini glass
    cv.hline(45, 49, 6, C("pink", 5))
    cv.set(45, 6, C("white", 6))
    cv.hline(46, 48, 7, C("pink", 4))
    cv.set(47, 8, C("steel", 5))
    cv.set(47, 9, C("steel", 4))
    cv.hline(46, 48, 10, C("teal", 4))  # glowing LED coaster
    # Cyan Highball on right
    cv.fill_rect(52, 7, 54, 10, C("teal", 4))
    cv.vline(52, 7, 10, C("glass", 6))
    cv.set(53, 6, C("pink", 5))  # neon straw
    cv.hline(51, 55, 11, C("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w01-bar-shelf.png (48x48, 3x3, Class A)
#    Backlit mirror-and-steel liquor display wall glowing with colorful neon bottles.
# ---------------------------------------------------------------------------
def gen_bar_shelf() -> Canvas:
    cv = Canvas(48, 48)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # Outer cabinet silhouette (x=2..45, y=1..46)
    # 1) Distinct 3/4 Top Roof Plane (y=1..7)
    cv.fill_rect(3, 2, 44, 7, C("steel", 3))
    cv.hline(4, 43, 1, out_tl)
    cv.hline(3, 44, 2, C("steel", 5))  # top-left bright bevel
    cv.hline(3, 44, 7, C("steel", 4))  # front roof cornice lip
    cv.vline(2, 2, 7, out_tl)
    cv.vline(45, 2, 7, out_br)
    # Recessed transformer / LED driver unit on top roof
    cv.fill_rect(13, 3, 34, 5, C("kuro", 2))
    cv.hline(13, 34, 3, C("kuro", 0))
    for vx in range(15, 30, 3):
        cv.vline(vx, 4, 5, C("kuro", 0))
    cv.set(31, 4, C("teal", 5))
    cv.set(33, 4, C("pink", 5))

    # 2) Main Display Body + Left 3/4 Depth Cheek (x=2..5 lit) & Right Frame (x=43..45 shaded)
    cv.fill_rect(2, 8, 45, 46, C("kuro", 1))
    cv.fill_rect(3, 8, 5, 45, C("steel", 3))  # left 3/4 side depth face
    cv.vline(3, 8, 45, C("steel", 4))
    cv.vline(2, 8, 46, out_tl)
    cv.fill_rect(43, 8, 44, 45, C("kuro", 2))
    cv.vline(45, 8, 46, out_br)
    cv.hline(2, 45, 8, C("kuro", 0))

    # 3) Three Backlit Mirror Alcoves (Tiers 1, 2, 3)
    shelf_tiers = [
        (9, 16, "teal"),
        (18, 25, "pink"),
        (27, 34, "teal"),
    ]
    bottle_palettes = [
        [("orange", 2), ("teal", 1), ("pink", 2), ("green", 1), ("blue", 2), ("yellow", 1)],
        [("pink", 1), ("blue", 2), ("orange", 1), ("teal", 2), ("red", 2), ("green", 2)],
        [("teal", 2), ("yellow", 2), ("pink", 1), ("orange", 2), ("green", 1), ("blue", 1)],
    ]

    for t_idx, (y0, y1, led_ramp) in enumerate(shelf_tiers):
        # Backlit mirror alcove
        for y in range(y0, y1 + 1):
            for x in range(6, 43):
                diag = (x + y) % 13
                if y == y0:
                    col = C(led_ramp, 3)  # upper hidden cove glow
                elif diag in (0, 1):
                    col = C("glass", 4)
                elif diag in (2, 3):
                    col = C("glass", 3)
                elif y >= y1 - 1:
                    col = C("glass", 2)
                else:
                    col = C("navy", 2) if (x % 12 != 0) else C("steel", 2)
                cv.set(x, y, col)

        # Inner alcove shadow frame
        cv.vline(6, y0, y1, C("kuro", 0))
        cv.vline(42, y0, y1, C("kuro", 1))

        # Draw 6 distinct glowing neon bottles on this shelf
        for b_idx, (bramp, shape_kind) in enumerate(bottle_palettes[t_idx]):
            bx = 8 + b_idx * 6  # bx..bx+3
            if shape_kind == 1:
                # Tall slim synth-bottle (width 3, height 6)
                cv.fill_rect(bx, y1 - 4, bx + 2, y1, C(bramp, 4))
                cv.vline(bx, y1 - 4, y1, C(bramp, 5))
                cv.vline(bx + 2, y1 - 4, y1, C(bramp, 2))
                cv.set(bx + 1, y1 - 6, C("white", 5))  # cap
                cv.set(bx + 1, y1 - 5, C(bramp, 4))  # neck
                cv.set(bx, y1 - 4, C("white", 6))  # glass shoulder specular
                cv.hline(bx, bx + 1, y1 - 2, C("white", 5))  # label
            else:
                # Wide square whiskey/liqueur decanter (width 4, height 5)
                cv.fill_rect(bx, y1 - 3, bx + 3, y1, C(bramp, 4))
                cv.vline(bx, y1 - 3, y1, C(bramp, 5))
                cv.vline(bx + 3, y1 - 3, y1, C(bramp, 2))
                cv.hline(bx + 1, bx + 2, y1 - 5, C("yellow", 5))  # stopper
                cv.hline(bx + 1, bx + 2, y1 - 4, C(bramp, 3))
                cv.set(bx, y1 - 3, C("white", 6))
                cv.fill_rect(bx + 1, y1 - 2, bx + 2, y1 - 1, C(bramp, 2))

        # Glowing LED shelf ledge at y1 + 1
        ledge_y = y1 + 1
        cv.hline(6, 42, ledge_y, C(led_ramp, 5))
        cv.hline(10, 26, ledge_y, C("glass", 6) if led_ramp == "teal" else C("white", 5))
        if ledge_y + 1 < 36:
            cv.hline(6, 42, ledge_y + 1, C("kuro", 0))

    # 4) Lower Bar-Back Credenza Base (y=36..46)
    cv.hline(3, 44, 36, C("steel", 4))
    cv.fill_rect(6, 37, 42, 44, C("kuro", 2))
    # Three sliding door panels
    for dx0, dx1 in ((7, 17), (19, 29), (31, 41)):
        cv.fill_rect(dx0, 38, dx1, 43, C("kuro", 1))
        cv.hline(dx0, dx1, 38, C("kuro", 3))
        cv.vline(dx0, 38, 43, C("kuro", 3))
        cv.vline(dx0 + 2, 40, 42, C("steel", 5))  # handle
    # Glowing cyan floor strip & bottom outline
    cv.hline(6, 42, 45, C("teal", 4))
    cv.hline(14, 34, 45, C("teal", 5))
    cv.hline(2, 45, 46, out_br)

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w01-bar-dj.png (64x32, 4x2, Class A)
#    Futuristic club DJ console with dual glowing turntables, equalizer bars, and mic boom.
# ---------------------------------------------------------------------------
def gen_bar_dj() -> Canvas:
    cv = Canvas(64, 32)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # Chamfered futuristic console silhouette (x=2..61, y=5..30)
    for y in range(5, 18):
        cham = max(0, 8 - y)  # top corners chamfered 3,2,1,0
        x0, x1 = 2 + cham, 61 - cham
        cv.set(x0, y, out_tl)
        cv.set(x1, y, out_br)
        for x in range(x0 + 1, x1):
            if y == 5:
                cv.set(x, y, out_tl if x < 34 else out_br)
            elif y == 6:
                cv.set(x, y, C("steel", 4) if x < 36 else C("steel", 3))
            else:
                cv.set(x, y, C("kuro", 3) if x < 32 else C("kuro", 2))

    # --- Dual Glowing 3/4 Elliptical Turntables ---
    for cx, ring_ramp, lbl_ramp in ((16, "teal", "pink"), (47, "pink", "teal")):
        cy = 11
        # Outer strobe LED halo
        cv.fill_ellipse(cx, cy, 8.2, 4.3, C(ring_ramp, 4))
        cv.stroke_ellipse(cx, cy, 8.2, 4.3, C(ring_ramp, 5), C(ring_ramp, 3))
        # Dark vinyl platter
        cv.fill_ellipse(cx, cy, 6.6, 3.3, C("kuro", 0))
        # Diagonal vinyl groove sheen
        cv.set(cx - 4, cy - 1, C("kuro", 3))
        cv.set(cx - 3, cy - 1, C("kuro", 2))
        cv.set(cx + 3, cy + 1, C("kuro", 2))
        cv.set(cx + 4, cy + 1, C("kuro", 3))
        # Center record label & silver spindle
        cv.fill_ellipse(cx, cy, 2.2, 1.2, C(lbl_ramp, 4))
        cv.set(cx, cy, C("white", 6))
        # Chrome tonearm on right of each platter + pitch fader
        cv.set(cx + 7, cy - 3, C("steel", 6))
        cv.vline(cx + 7, cy - 2, cy + 1, C("steel", 5))
        cv.set(cx + 5, cy + 1, C("white", 5))
        # Pitch slider
        cv.vline(cx - 9, cy - 2, cy + 2, C("kuro", 1))
        cv.set(cx - 9, cy, C(ring_ramp, 5))

    # --- Center 4-Channel Cyber Mixer (x=26..37, y=7..15) ---
    cv.fill_rect(26, 7, 37, 15, C("kuro", 1))
    cv.stroke_rect(26, 7, 37, 15, C("steel", 2))
    # EQ rotary pots & faders
    for fx in (28, 30, 33, 35):
        cv.set(fx, 8, C("steel", 5))
        cv.set(fx, 9, C("teal", 4))
        cv.vline(fx, 11, 13, C("kuro", 0))
        cv.set(fx, 11 + (fx % 2), C("white", 6))
    # Stereo VU LED ladder in center (x=31..32)
    for lx in (31, 32):
        cv.set(lx, 12, C("green", 4))
        cv.set(lx, 11, C("yellow", 4))
        cv.set(lx, 10, C("pink", 5))
    # Crossfader
    cv.hline(29, 34, 14, C("kuro", 0))
    cv.set(32, 14, C("orange", 5))

    # --- Articulated Mic Boom (left rear: x=7..13, y=1..7) ---
    cv.vline(8, 3, 6, C("steel", 4))
    cv.vline(7, 3, 6, out_tl)
    cv.line(8, 3, 11, 1, C("steel", 5))
    cv.line(8, 2, 11, 1, out_tl)
    # Mic head capsule with cyan LED ring
    cv.fill_rect(11, 1, 13, 3, C("kuro", 2))
    cv.set(12, 2, C("teal", 5))
    cv.set(13, 2, C("white", 6))

    # --- Holographic Waveform Visor Lip along Front of Top Deck (x=11..52, y=15..17) ---
    cv.fill_rect(11, 16, 52, 17, C("glass", 2))
    cv.hline(11, 52, 15, C("glass", 5))
    wave_h = [1, 2, 1, 3, 2, 1, 2, 3, 1, 2, 3, 2, 1, 2]
    for i, wh in enumerate(wave_h):
        wx = 13 + i * 3
        col = C("teal", 5) if i % 2 == 0 else C("pink", 5)
        cv.vline(wx, 17 - min(2, wh), 17, col)

    # --- Front Club Facade with Giant Spectrum Equalizer Matrix (y=18..30) ---
    cv.fill_rect(2, 18, 61, 30, C("kuro", 1))
    cv.vline(2, 15, 30, out_tl)
    cv.vline(61, 15, 30, out_br)
    cv.hline(3, 60, 18, C("steel", 4))

    # Left & Right beveled armor pods (x=3..11 and x=52..60)
    cv.fill_rect(3, 19, 10, 28, C("steel", 2))
    cv.vline(3, 19, 28, C("steel", 4))
    cv.line(5, 21, 9, 25, C("teal", 5))
    cv.line(5, 22, 9, 26, C("teal", 3))

    cv.fill_rect(53, 19, 60, 28, C("kuro", 2))
    cv.line(58, 21, 54, 25, C("teal", 4))
    cv.line(58, 22, 54, 26, C("teal", 2))

    # Center recessed EQ screen (x=12..51, y=19..28)
    cv.fill_rect(12, 19, 51, 28, C("kuro", 0))
    cv.stroke_rect(11, 19, 52, 28, C("kuro", 2))
    eq_bars = [3, 5, 7, 6, 8, 5, 7, 8, 6, 4, 7, 5, 3]
    for idx, bh in enumerate(eq_bars):
        bx = 13 + idx * 3
        for step in range(bh):
            by = 27 - step
            if step <= 2:
                bcol = C("teal", 4) if idx % 2 == 0 else C("green", 4)
            elif step <= 4:
                bcol = C("yellow", 4) if step == 3 else C("orange", 4)
            elif step <= 6:
                bcol = C("pink", 4)
            else:
                bcol = C("pink", 5)
            cv.hline(bx, bx + 1, by, bcol)
        # Peak hold bright LED dot
        peak_y = max(20, 27 - bh)
        cv.hline(bx, bx + 1, peak_y, C("white", 6) if bh >= 7 else C("glass", 6))

    # Luminous floor underglow & crisp bottom outline
    cv.hline(6, 57, 29, C("teal", 5))
    cv.hline(20, 43, 29, C("pink", 5))
    cv.hline(2, 61, 30, out_br)

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w01-bar-spk.png (32x48, 2x3, Class A)
#    Stacked matte-black bass speaker tower with pulsing teal LED trim rings.
# ---------------------------------------------------------------------------
def gen_bar_spk() -> Canvas:
    cv = Canvas(32, 48)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # 1) 3/4 Top Cabinet Face (y=2..9, x=4..27)
    cv.fill_rect(5, 3, 26, 9, C("asphalt", 3))
    cv.hline(6, 25, 2, out_tl)
    cv.hline(5, 26, 3, C("steel", 4))  # top-left lit bevel
    cv.hline(5, 26, 9, C("steel", 3))  # front top lip
    cv.vline(4, 3, 9, out_tl)
    cv.vline(27, 3, 9, out_br)
    # Recessed rigging handles & status strip on top plane
    cv.fill_rect(6, 5, 8, 7, C("kuro", 0))
    cv.fill_rect(23, 5, 25, 7, C("kuro", 0))
    cv.fill_rect(11, 5, 20, 6, C("kuro", 1))
    cv.hline(12, 17, 5, C("teal", 5))
    cv.set(19, 5, C("pink", 5))

    # 2) Twin Stacked Matte-Slate Cabinet Body (y=10..44, x=4..27)
    cv.fill_rect(4, 10, 27, 44, C("kuro", 1))
    # Left lit 3/4 bevel cheek (x=5..6) & right shaded cheek (x=25..26)
    cv.fill_rect(5, 10, 6, 43, C("asphalt", 3))
    cv.vline(4, 10, 45, out_tl)
    cv.fill_rect(25, 10, 26, 43, C("kuro", 0))
    cv.vline(27, 10, 45, out_br)

    # Upper Horn + Mid-Bass Module (y=10..23)
    cv.fill_rect(7, 10, 24, 23, C("asphalt", 1))
    for cx_b, cy_b in ((7, 10), (24, 10), (7, 23), (24, 23)):
        cv.set(cx_b, cy_b, C("steel", 4))
    # Wide compression horn tweeter slot (y=11..13)
    cv.fill_rect(9, 11, 22, 13, C("kuro", 0))
    cv.hline(10, 21, 13, C("steel", 2))
    cv.hline(13, 18, 12, C("teal", 4))
    # Upper Mid-Woofer with pulsing teal LED ring (cx=15.5, cy=18.5)
    cv.fill_ellipse(15.5, 18.5, 5.2, 4.2, C("teal", 4))
    cv.stroke_ellipse(15.5, 18.5, 5.2, 4.2, C("glass", 6), C("teal", 3))
    cv.fill_ellipse(15.5, 18.5, 3.8, 2.9, C("kuro", 0))
    cv.fill_ellipse(15.5, 18.5, 1.8, 1.4, C("steel", 3))
    cv.set(15, 18, C("steel", 5))

    # Inter-cabinet coupling seam (y=24)
    cv.hline(5, 26, 24, C("kuro", 0))
    cv.hline(8, 10, 24, C("steel", 4))
    cv.hline(21, 23, 24, C("steel", 3))

    # Lower Giant 18" Subwoofer Module (y=25..44)
    cv.fill_rect(7, 25, 24, 43, C("asphalt", 1))
    for cx_b, cy_b in ((7, 25), (24, 25), (7, 43), (24, 43)):
        cv.set(cx_b, cy_b, C("steel", 4))
    # Woven acoustic mesh texture in background
    for my in range(26, 40):
        for mx in range(8, 24):
            if (mx + my) % 2 == 0:
                cv.set(mx, my, C("kuro", 1))

    # Double pulsing Teal LED Trim Ring around Subwoofer (cx=15.5, cy=33.0)
    cv.fill_ellipse(15.5, 33.0, 8.2, 7.2, C("teal", 2))
    cv.fill_ellipse(15.5, 33.0, 7.6, 6.6, C("teal", 5))
    cv.stroke_ellipse(15.5, 33.0, 7.6, 6.6, C("glass", 6), C("teal", 3))
    # Deep concave subwoofer cone (interior lit on bottom-right, shadowed on top-left)
    cv.fill_ellipse(15.5, 33.0, 6.1, 5.2, C("kuro", 0))
    for cy_i in range(29, 38):
        for cx_i in range(10, 22):
            nx = (cx_i - 15.5) / 5.4
            ny = (cy_i - 33.0) / 4.5
            r2 = nx * nx + ny * ny
            if 0.25 < r2 <= 1.0:
                col = C("asphalt", 2) if (nx + ny) > 0.2 else C("kuro", 1)
                cv.set(cx_i, cy_i, col)
    # Convex center dustcap (lit top-left!)
    cv.fill_ellipse(15.5, 33.0, 2.6, 2.2, C("steel", 2))
    cv.set(14, 32, C("steel", 5))
    cv.set(15, 32, C("white", 5))
    cv.set(14, 33, C("steel", 4))

    # Dual bottom bass-reflex ports (y=41..42)
    cv.fill_rect(8, 41, 13, 42, C("kuro", 0))
    cv.hline(9, 12, 42, C("teal", 3))
    cv.fill_rect(18, 41, 23, 42, C("kuro", 0))
    cv.hline(19, 22, 42, C("teal", 3))

    # Heavy shock-isolation feet (y=44..46)
    cv.hline(4, 27, 44, out_br)
    cv.fill_rect(5, 45, 10, 46, C("kuro", 2))
    cv.hline(5, 10, 46, out_br)
    cv.fill_rect(21, 45, 26, 46, C("kuro", 2))
    cv.hline(21, 26, 46, out_br)

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w01-bar-booth.png (64x48, 4x3, Class A)
#    Plush crimson-upholstered cyber club VIP booth wrapping a glowing glass cocktail table.
# ---------------------------------------------------------------------------
def gen_bar_booth() -> Canvas:
    cv = Canvas(64, 48)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # U-shaped semi-circular VIP booth geometry (x=2..61, y=2..41)
    for y in range(2, 42):
        for x in range(2, 62):
            # Outer rounded-top U boundary
            dx_l = max(0, 10 - x)
            dx_r = max(0, x - 53)
            dx_c = max(dx_l, dx_r)
            dy_t = max(0, 10 - y)
            if dx_c * dx_c + dy_t * dy_t > 68:
                continue

            # Front center opening for the cocktail table (x=18..45, y=29..41)
            if 18 <= x <= 45 and y >= 31:
                continue
            # Inner rounded cutout of seat well (x=18..45, y=21..30)
            in_seat_well = (17 <= x <= 46 and y >= 22)

            # Determine zone of the U-booth:
            # 1) Outer dark-steel shell + neon magenta piping (1..2px border)
            is_outer_shell = (
                y <= 3
                or x <= 3
                or x >= 60
                or (dx_c * dx_c + dy_t * dy_t >= 50)
            )
            if is_outer_shell:
                if y == 2 or x == 2:
                    cv.set(x, y, out_tl)
                elif x == 61:
                    cv.set(x, y, out_br)
                else:
                    cv.set(x, y, C("pink", 4) if (y == 3 or x in (3, 60)) else C("steel", 3))
                continue

            # 2) Top 3/4 Plush Crimson Bolster Roll
            #    Across back: y=4..10; down left wing: x=4..10; down right wing: x=53..59
            in_top_roll = (y <= 10) or (x <= 10 and y <= 35) or (x >= 53 and y <= 35)
            if in_top_roll:
                # Radial / channel tufting seams every 6px
                tuft = ((x + y) % 7 == 0) if (x <= 10 or x >= 53) else (x % 7 == 0)
                if tuft:
                    col = C("maple", 2)
                elif y <= 6 or (x <= 6 and y <= 28):
                    col = C("red", 5) if x < 36 else C("red", 4)
                elif x >= 56:
                    col = C("maple", 4)
                else:
                    col = C("red", 3)
                cv.set(x, y, col)
                continue

            # 3) Vertical Tufted Inner Backrest
            #    Across back: y=11..20; inner wings: x=11..13 (left), x=50..52 (right) up to y=34
            in_backrest = (y <= 20) or (x <= 13 and y <= 34) or (x >= 50 and y <= 34)
            if in_backrest:
                seam = (x % 7 == 0) if y <= 20 else (y % 6 == 0)
                dimple = seam and (y in (15, 19) or x in (12, 51))
                if dimple:
                    col = C("maple", 0)
                elif seam:
                    col = C("maple", 1)
                elif y == 11:
                    col = C("maple", 2)
                else:
                    col = C("red", 3) if x < 34 else C("maple", 4)
                cv.set(x, y, col)
                continue

            # 4) Horizontal Cushioned Seat Bench
            #    Rear bench: y=21..28 (x=14..49); Side wing benches: x=11..17 & x=46..52 (y=21..36)
            if (y <= 28 and 14 <= x <= 49) or (y <= 36 and not in_seat_well):
                cush_seam = (x % 8 == 0) if y <= 28 else (y % 7 == 0)
                if y == 21:
                    col = C("maple", 1)  # crease where backrest meets seat
                elif cush_seam:
                    col = C("maple", 2)
                elif y <= 24 or x <= 14:
                    col = C("red", 4)
                else:
                    col = C("red", 2)
                cv.set(x, y, col)
                continue

            # 5) Front Seat Base Apron & Magenta Underglow (rear y=29..30, wing fronts y=36..41)
            if not in_seat_well or y <= 30:
                ay = y - 29 if y <= 30 else y - 37
                if ay <= 0:
                    col = C("maple", 0)
                elif ay in (1, 2):
                    col = C("kuro", 2) if x < 32 else C("kuro", 1)
                elif ay == 3:
                    col = C("pink", 4)
                else:
                    col = out_br
                cv.set(x, y, col)

    # Clean wing front outlines (x=3..17 and x=46..60, y=36..41)
    for wx0, wx1 in ((3, 17), (46, 60)):
        cv.fill_rect(wx0, 36, wx1, 39, C("kuro", 2) if wx0 < 30 else C("kuro", 1))
        cv.hline(wx0, wx1, 36, C("maple", 1))
        cv.hline(wx0 + 1, wx1 - 1, 40, C("pink", 4))
        cv.stroke_rect(wx0, 36, wx1, 41, out_br)

    # --- Central Glowing Glass Cocktail Table (x=19..44, y=25..46) ---
    # Pedestal & Weighted Elliptical Floor Base first (y=36..46)
    cv.fill_ellipse(31.5, 43.5, 8.5, 2.5, C("kuro", 0))
    cv.fill_ellipse(31.5, 43.2, 7.5, 2.0, C("teal", 4))
    cv.fill_ellipse(31.5, 42.8, 6.0, 1.5, C("steel", 3))
    cv.fill_rect(29, 36, 34, 42, C("steel", 2))
    cv.vline(30, 36, 42, C("steel", 5))
    cv.vline(34, 36, 42, out_br)

    # Table Rim & Glowing Cyan Tabletop (x=19..44, y=25..36)
    # Dark steel skirt thickness
    cv.fill_ellipse(31.5, 31.8, 12.6, 5.2, out_br)
    cv.fill_ellipse(31.5, 31.0, 12.2, 4.8, C("steel", 2))
    # Glowing cyan neon tabletop rim
    cv.fill_ellipse(31.5, 29.8, 12.2, 4.8, C("teal", 5))
    cv.stroke_ellipse(31.5, 29.8, 12.2, 4.8, C("glass", 6), C("teal", 4))
    # Smoked glossy cyan glass center with diagonal specular
    for ty in range(26, 34):
        for tx in range(21, 43):
            nx = (tx - 31.5) / 10.6
            ny = (ty - 29.8) / 3.6
            if nx * nx + ny * ny <= 1.0:
                diag = (tx - 2 * ty) % 11
                gcol = C("glass", 4) if diag in (0, 1) else (C("glass", 2) if tx < 33 else C("glass", 1))
                cv.set(tx, ty, gcol)

    # Drinks & Chilled Synth-Champagne Bucket on VIP Table
    # Center-left chrome chiller + glowing cyan bottle (x=25..28, y=23..29)
    cv.fill_rect(25, 26, 28, 29, C("steel", 4))
    cv.vline(25, 26, 29, C("steel", 6))
    cv.vline(28, 26, 29, C("kuro", 1))
    cv.fill_rect(26, 23, 27, 25, C("teal", 5))
    cv.set(26, 23, C("white", 6))
    # Two VIP cocktail glasses (magenta & gold-amber)
    cv.fill_rect(33, 26, 34, 29, C("pink", 5))
    cv.set(33, 26, C("white", 6))
    cv.fill_rect(37, 27, 38, 30, C("orange", 5))
    cv.set(37, 27, C("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w01-bar-tbl.png (32x32, 2x2, Class A)
#    Sleek metallic cocktail table with glowing rim and two neon synth-drink glasses.
# ---------------------------------------------------------------------------
def gen_bar_tbl() -> Canvas:
    cv = Canvas(32, 32)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # 1) Weighted 3/4 Disc Floor Base (cx=15.5, cy=27.5)
    cv.fill_ellipse(15.5, 27.8, 9.2, 3.2, out_br)
    cv.fill_ellipse(15.5, 27.3, 8.3, 2.6, C("teal", 4))
    cv.stroke_ellipse(15.5, 27.3, 8.3, 2.6, C("glass", 6), C("teal", 3))
    cv.fill_ellipse(15.5, 26.9, 6.5, 1.9, C("steel", 3))
    cv.hline(11, 16, 26, C("steel", 5))

    # 2) Sleek Metallic Telescoping Pedestal Column (x=13..18, y=17..26)
    for y in range(17, 27):
        cv.set(13, y, out_tl)
        cv.set(14, y, C("steel", 4))
        cv.set(15, y, C("steel", 6))
        cv.set(16, y, C("steel", 3))
        cv.set(17, y, C("kuro", 2))
        cv.set(18, y, out_br)
    # Glowing magenta accent collar mid-pole
    cv.hline(14, 17, 21, C("pink", 5))
    cv.set(14, 21, C("white", 6))
    cv.hline(14, 17, 22, C("pink", 3))

    # 3) 3/4 Elliptical Tabletop (cx=15.5, cy=10.5, rx=12.2, ry=6.0)
    # Cylindrical metallic rim thickness + magenta under-lip
    cv.fill_ellipse(15.5, 12.6, 12.6, 6.2, out_br)
    cv.fill_ellipse(15.5, 11.8, 11.8, 5.6, C("pink", 4))
    cv.fill_ellipse(15.5, 11.2, 11.8, 5.6, C("steel", 3))
    # Bright glowing cyan LED tabletop rim
    cv.fill_ellipse(15.5, 10.2, 11.8, 5.5, C("teal", 5))
    cv.stroke_ellipse(15.5, 10.2, 11.8, 5.5, C("glass", 6), C("teal", 4))
    # Outer 1px dark outline around upper tabletop arc
    cv.stroke_ellipse(15.5, 10.2, 12.6, 6.2, out_tl, out_br)

    # Dark smoked-glass tabletop interior with crisp diagonal reflection
    for y in range(5, 16):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.2
            ny = (y - 10.2) / 4.3
            if nx * nx + ny * ny <= 1.0:
                diag = (x - 2 * y) % 10
                if diag in (0, 1):
                    col = C("glass", 4)
                elif diag == 2:
                    col = C("glass", 2)
                else:
                    col = C("glass", 1) if x < 16 else C("glass", 0)
                cv.set(x, y, col)

    # 4) Two Neon Synth-Drink Glasses on Tabletop
    # Left: Tall glowing magenta synth-highball (x=9..12, y=3..10)
    cv.hline(9, 12, 10, C("teal", 4))  # glowing coaster
    cv.fill_rect(10, 4, 11, 9, C("pink", 4))
    cv.vline(10, 4, 9, C("pink", 5))
    cv.set(10, 4, C("white", 6))
    cv.vline(9, 4, 9, out_tl)
    cv.vline(12, 4, 9, out_br)
    cv.set(11, 2, C("teal", 5))  # neon straw tip
    cv.set(11, 3, C("teal", 5))

    # Right: Wide amber-gold cyber martini glass (x=18..22, y=4..11)
    cv.hline(18, 22, 5, C("yellow", 5))
    cv.set(18, 5, C("white", 6))
    cv.hline(19, 21, 6, C("orange", 5))
    cv.set(20, 7, C("orange", 4))
    cv.set(20, 8, C("steel", 6))
    cv.set(20, 9, C("steel", 4))
    cv.hline(19, 21, 10, C("pink", 4))  # glowing coaster
    cv.set(17, 5, out_tl)
    cv.set(23, 5, out_br)

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w01-bar-juke.png (32x48, 2x3, Class A)
#    Retro-cyber jukebox kiosk with glowing neon tubes and holographic track list.
# ---------------------------------------------------------------------------
def gen_bar_juke() -> Canvas:
    cv = Canvas(32, 48)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # 1) Arched 3/4 Top Crown & Twin Glowing Arch Neon Tubes (y=2..13, x=4..27)
    for y in range(2, 14):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 12.5) / 10.5
            r = math.sqrt(nx * nx + ny * ny)
            if r > 1.05:
                continue
            if r > 0.94:
                cv.set(x, y, out_tl if x < 17 else out_br)
            elif r > 0.80:
                # Visible 3/4 metallic hood top + outer hot-magenta neon arch
                if y <= 5:
                    cv.set(x, y, C("steel", 5) if x < 16 else C("steel", 3))
                else:
                    cv.set(x, y, C("pink", 5) if x < 18 else C("pink", 4))
            elif r > 0.67:
                # Chrome separator rib + hot magenta arch core
                cv.set(x, y, C("white", 6) if (y <= 6 and 12 <= x <= 18) else C("pink", 4))
            elif r > 0.55:
                # Inner electric-cyan neon arch
                cv.set(x, y, C("glass", 6) if x < 16 else C("teal", 5))
            else:
                cv.set(x, y, C("navy", 1))

    # Central chrome crest fin on 3/4 top hood (x=15..16, y=2..6)
    cv.fill_rect(15, 2, 16, 6, C("steel", 6))
    cv.set(15, 2, C("white", 6))

    # 2) Main Kiosk Body & Side Bubble-Neon Pillars (y=13..44, x=4..27)
    cv.fill_rect(4, 13, 27, 44, C("kuro", 1))
    cv.vline(4, 12, 45, out_tl)
    cv.vline(27, 12, 45, out_br)

    # Left (x=5..7) & Right (x=24..26) segmented glowing neon tubes
    for y in range(13, 42):
        if y % 6 == 0:
            # Chrome tube clasp rings
            cv.hline(5, 7, y, C("steel", 5))
            cv.hline(24, 26, y, C("steel", 4))
        elif y < 27:
            # Upper magenta plasma tubes
            cv.set(5, y, C("pink", 5))
            cv.set(6, y, C("white", 5) if y % 3 == 1 else C("pink", 4))
            cv.set(7, y, C("pink", 2))
            cv.set(24, y, C("pink", 3))
            cv.set(25, y, C("pink", 5))
            cv.set(26, y, C("pink", 2))
        else:
            # Lower warm amber-gold plasma tubes
            cv.set(5, y, C("yellow", 5))
            cv.set(6, y, C("orange", 5))
            cv.set(7, y, C("orange", 3))
            cv.set(24, y, C("orange", 3))
            cv.set(25, y, C("orange", 5))
            cv.set(26, y, C("orange", 2))

    # 3) Recessed Holographic Vinyl & Track-List Display Bay (x=8..23, y=11..26)
    cv.fill_rect(8, 11, 23, 26, C("navy", 0))
    cv.stroke_rect(8, 11, 23, 26, C("kuro", 2))
    # Spinning holographic laser-vinyl mechanism at top (cx=15.5, cy=14.0)
    cv.fill_ellipse(15.5, 14.0, 5.2, 2.4, C("teal", 4))
    cv.fill_ellipse(15.5, 14.0, 3.5, 1.5, C("kuro", 0))
    cv.fill_ellipse(15.5, 14.0, 1.6, 0.9, C("orange", 5))
    cv.set(15, 14, C("white", 6))
    cv.line(20, 12, 18, 14, C("steel", 5))  # laser pickup arm

    # Floating Holographic Track List (y=18..25)
    track_rows = [
        (18, "teal", 9),
        (20, "pink", 11),  # highlighted active track!
        (22, "teal", 8),
        (24, "teal", 10),
    ]
    for ty, tramp, tlen in track_rows:
        cv.set(10, ty, C("white", 6) if tramp == "pink" else C("glass", 6))
        cv.hline(12, 12 + tlen - 2, ty, C(tramp, 5) if tramp == "pink" else C(tramp, 4))

    # 4) Protruding 3/4 Control Shelf Deck (x=3..28, y=27..31)
    cv.fill_rect(3, 27, 28, 31, C("steel", 3))
    cv.hline(3, 28, 27, C("steel", 5))
    cv.vline(3, 27, 31, out_tl)
    cv.vline(28, 27, 31, out_br)
    cv.hline(3, 28, 31, C("kuro", 0))
    # Colorful arcade track selector buttons + glowing cred-slot
    btn_cols = [C("teal", 5), C("pink", 5), C("yellow", 5), C("green", 5), C("teal", 5)]
    for bi, bcol in enumerate(btn_cols):
        cv.hline(6 + bi * 3, 7 + bi * 3, 29, bcol)
    cv.fill_rect(23, 28, 25, 30, C("kuro", 0))
    cv.set(24, 29, C("orange", 5))

    # 5) Lower Illuminated Chrome Lattice Speaker Grille & Feet (y=32..46)
    cv.fill_rect(8, 32, 23, 42, C("pink", 1))
    for gy in range(32, 43):
        for gx in range(8, 24):
            dist = abs(gx - 15.5) + abs(gy - 37.0)
            if (gx + gy) % 3 == 0 or (gx - gy) % 3 == 0:
                cv.set(gx, gy, C("steel", 4) if gx < 16 else C("steel", 3))
            elif dist < 5.5:
                cv.set(gx, gy, C("orange", 4) if dist < 3.0 else C("pink", 4))
            else:
                cv.set(gx, gy, C("navy", 1))
    cv.stroke_rect(8, 32, 23, 42, C("steel", 2))

    # Chrome lower bumper & heavy feet (y=43..46)
    cv.hline(5, 26, 43, C("steel", 5))
    cv.hline(4, 27, 44, out_br)
    cv.fill_rect(5, 45, 9, 46, C("kuro", 2))
    cv.hline(5, 9, 46, out_br)
    cv.fill_rect(22, 45, 26, 46, C("kuro", 2))
    cv.hline(22, 26, 46, out_br)

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w01-bar-pool.png (64x32, 4x2, Class A)
#    Dark slate billiard table with glowing cyan pocket rails and scattered glossy balls.
# ---------------------------------------------------------------------------
def gen_bar_pool() -> Canvas:
    cv = Canvas(64, 32)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # 1) Top Frame & Rails (3/4 top face: x=2..61, y=3..19)
    cv.fill_rect(3, 4, 60, 19, C("kuro", 2))
    cv.hline(4, 59, 3, out_tl)
    cv.hline(3, 60, 4, C("steel", 4))  # top-left outer frame highlight
    cv.hline(3, 60, 19, C("steel", 3))  # front rail bevel
    cv.vline(2, 4, 20, out_tl)
    cv.vline(61, 4, 20, out_br)

    # Glowing Cyan Neon Rail Inlays along top (y=5) and bottom (y=18) rails, broken at center side pockets
    for rx0, rx1 in ((8, 28), (35, 55)):
        cv.hline(rx0, rx1, 5, C("teal", 5))
        cv.hline(rx0 + 3, rx1 - 6, 5, C("glass", 6))
        cv.hline(rx0, rx1, 18, C("teal", 5))
        cv.hline(rx0 + 4, rx1 - 4, 18, C("glass", 6))
    # Left & Right glowing cyan end-rail inlays (x=4 and x=59, y=8..15)
    cv.vline(4, 8, 15, C("glass", 6))
    cv.vline(5, 8, 15, C("teal", 5))
    cv.vline(58, 8, 15, C("teal", 4))
    cv.vline(59, 8, 15, C("teal", 5))

    # Magenta diamond rail sights
    for sx in (14, 22, 41, 49):
        cv.set(sx, 4, C("pink", 5))
        cv.set(sx, 19, C("pink", 5))

    # 2) Dark Cyber-Slate Felt Bed (x=7..56, y=6..17)
    for y in range(6, 18):
        for x in range(7, 57):
            if y == 6 or x == 7:
                # Under-cushion cast shadow from top-left lighting
                col = C("navy", 0)
            elif y == 17:
                col = C("teal", 2)
            elif x == 56:
                col = C("glass", 2)
            elif x == 18:
                # Subtle baize head-string line
                col = C("glass", 2) if y % 2 == 0 else C("navy", 2)
            else:
                # Smooth deep tournament slate-blue cloth with subtle center sheen
                dist = abs(x - 31.5) / 24.0 + abs(y - 11.5) / 8.0
                col = C("glass", 1) if dist < 0.75 else C("navy", 1)
            cv.set(x, y, col)

    # 3) Six Laser-Rimmed Pocket Wells (4 corners + 2 side pockets)
    pockets = [(6, 6), (31, 5), (57, 6), (6, 17), (31, 18), (57, 17)]
    for px, py in pockets:
        cv.fill_rect(px - 2, py - 1, px + 2, py + 1, C("steel", 4))
        cv.fill_rect(px - 1, py - 1, px + 1, py + 1, C("kuro", 0))
        cv.set(px - 2, py, C("teal", 5))
        cv.set(px + 2, py, C("teal", 4))

    # 4) Scattered Glossy Billiard Balls (2x2 spheres with 1px specular catchlight)
    balls = [
        (14, 11, C("white", 6), C("white", 4)),    # Cue ball
        (36, 9, C("white", 6), C("yellow", 4)),    # 1-Yellow
        (41, 8, C("white", 6), C("blue", 4)),      # 2-Blue
        (43, 13, C("white", 6), C("red", 4)),      # 3-Red
        (47, 10, C("white", 6), C("pink", 5)),     # 4-Magenta
        (51, 13, C("white", 6), C("orange", 5)),   # 5-Orange
        (32, 13, C("white", 6), C("green", 4)),    # 6-Emerald
        (39, 11, C("white", 6), C("kuro", 1)),     # 8-Ball
    ]
    for bx, by, hi, body in balls:
        cv.set(bx + 1, by + 2, C("navy", 0))  # drop shadow on felt
        cv.set(bx + 2, by + 1, C("navy", 0))
        cv.fill_rect(bx, by, bx + 1, by + 1, body)
        cv.set(bx, by, hi)

    # 5) Carbon-Neon Cue Stick resting diagonally across left rail (from (9, 17) to (23, 8))
    cv.line(9, 17, 23, 8, C("steel", 5))
    cv.line(9, 17, 13, 14, C("kuro", 1))  # grip wrap
    cv.set(23, 8, C("teal", 5))  # glowing laser cue tip

    # 6) Front Cabinet Apron & Angled Cyber Pedestal Legs (y=20..30)
    cv.hline(3, 60, 20, C("kuro", 0))
    cv.fill_rect(4, 21, 59, 25, C("kuro", 2))
    cv.vline(4, 21, 25, out_tl)
    cv.vline(59, 21, 25, out_br)
    cv.hline(4, 59, 25, out_br)
    # Left lit bevel on cabinet skirt
    cv.fill_rect(5, 21, 18, 24, C("kuro", 3))

    # Central Illuminated Ball-Return Window (x=23..40, y=22..24)
    cv.fill_rect(23, 22, 40, 24, C("kuro", 0))
    cv.hline(24, 39, 22, C("pink", 4))
    for rx, rcol in ((26, C("yellow", 5)), (29, C("teal", 5)), (32, C("pink", 5)), (35, C("orange", 5))):
        cv.hline(rx, rx + 1, 23, rcol)

    # Twin Heavy Angled Cyber-Steel Pedestal Legs (left x=7..16, right x=47..56, y=25..30)
    for lx0, lx1, is_l in ((7, 16, True), (47, 56, False)):
        cv.fill_rect(lx0, 25, lx1, 29, C("steel", 3) if is_l else C("kuro", 2))
        cv.vline(lx0, 25, 29, out_tl)
        cv.vline(lx0 + 1, 25, 28, C("steel", 5) if is_l else C("steel", 3))
        cv.vline(lx1, 25, 29, out_br)
        # Glowing cyan floor leveler disc
        cv.hline(lx0 + 1, lx1 - 1, 29, C("teal", 5))
        cv.hline(lx0, lx1, 30, out_br)

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w01-bar-laser.png (32x48, 2x3, Class A)
#    Tripod-mounted club strobe and multi-lens laser emitter array.
# ---------------------------------------------------------------------------
def gen_bar_laser() -> Canvas:
    cv = Canvas(32, 48)
    out_tl = C("kuro", 1)
    out_br = C("kuro", 0)

    # 1) Central Telescoping Mast (x=14..17, y=12..42) drawn before tripod foreground
    for y in range(12, 42):
        cv.set(14, y, out_tl)
        cv.set(15, y, C("steel", 6) if y < 24 else C("steel", 4))
        cv.set(16, y, C("steel", 3) if y < 24 else C("kuro", 2))
        cv.set(17, y, out_br)
        # Coiled power cable detail
        if y in (16, 20, 27, 30):
            cv.set(15, y, C("kuro", 0))
            cv.set(16, y, C("pink", 4))

    # High-vis amber safety locking collars (y=23..24 and y=33..34)
    for cy in (23, 33):
        cv.fill_rect(13, cy, 18, cy + 1, C("orange", 5))
        cv.set(13, cy, out_tl)
        cv.set(18, cy + 1, out_br)

    # 2) Wide 3/4 Tripod Stand Base (y=34..46, x=3..28)
    # Horizontal spreader brace at y=40
    cv.hline(9, 22, 40, C("steel", 3))
    cv.hline(9, 22, 41, out_br)

    # Left diagonal leg (14,34 -> 5,45) & Right diagonal leg (17,34 -> 26,45)
    for step in range(12):
        ly = 34 + step
        lx = 14 - (step * 9) // 11
        rx = 17 + (step * 9) // 11
        # Left leg (3px wide, top-left lit)
        cv.set(lx - 1, ly, out_tl)
        cv.set(lx, ly, C("steel", 5))
        cv.set(lx + 1, ly, C("kuro", 2))
        cv.set(lx + 2, ly, out_br)
        # Right leg (3px wide)
        cv.set(rx - 2, ly, out_tl)
        cv.set(rx - 1, ly, C("steel", 3))
        cv.set(rx, ly, C("kuro", 1))
        cv.set(rx + 1, ly, out_br)

    # Three rubberized tripod feet with glowing teal floor safety rings
    for fx0, fx1, fy in ((3, 7, 45), (24, 28, 45), (14, 17, 42)):
        cv.hline(fx0, fx1, fy, C("teal", 5))
        cv.hline(fx0, fx1, fy + 1, out_br)
        cv.set(fx0, fy, out_tl)
        cv.set(fx1, fy, out_br)

    # 3) Horizontal Truss Crossbar (x=2..29, y=10..12)
    cv.fill_rect(2, 10, 29, 12, C("steel", 3))
    cv.hline(2, 29, 10, C("steel", 5))
    cv.hline(2, 29, 12, out_br)
    cv.set(2, 11, out_tl)
    cv.set(29, 11, out_br)

    # 4) Central DMX Laser Controller Box (x=11..20, y=2..10) with visible 3/4 top face
    cv.fill_rect(12, 3, 19, 5, C("steel", 4))  # 3/4 top plane
    cv.hline(12, 19, 2, out_tl)
    cv.hline(12, 19, 3, C("steel", 6))
    cv.fill_rect(11, 6, 20, 10, C("kuro", 1))  # front DMX readout face
    cv.vline(11, 3, 10, out_tl)
    cv.vline(20, 3, 10, out_br)
    cv.fill_rect(13, 7, 16, 8, C("pink", 5))  # glowing DMX channel digits
    cv.set(18, 7, C("green", 5))
    cv.set(18, 8, C("teal", 5))

    # 5) Outer Left & Right Multi-Lens Laser Emitter Pods (x=2..9, y=5..15 and x=22..29, y=5..15)
    for px0, px1, is_left in ((2, 9, True), (22, 29, False)):
        # Visible 3/4 dark-steel top hood (y=5..8)
        cv.fill_rect(px0 + 1, 6, px1 - 1, 8, C("steel", 4) if is_left else C("steel", 3))
        cv.hline(px0 + 1, px1 - 1, 5, out_tl)
        cv.hline(px0 + 1, px1 - 1, 6, C("steel", 5) if is_left else C("steel", 4))
        # Dark aperture front face (y=9..15)
        cv.fill_rect(px0 + 1, 9, px1 - 1, 14, C("kuro", 0))
        cv.vline(px0, 6, 14, out_tl)
        cv.vline(px1, 6, 14, out_br)
        cv.hline(px0, px1, 15, out_br)
        # Dual laser apertures: Acid-Emerald/Cyan + Hot-Magenta with bright core!
        lx_a, lx_b = px0 + 2, px0 + 5
        cv.fill_rect(lx_a, 10, lx_a + 1, 12, C("green", 5) if is_left else C("teal", 5))
        cv.set(lx_a, 10, C("white", 6))
        cv.set(lx_a, 13, C("teal", 4))
        cv.fill_rect(lx_b, 10, lx_b + 1, 12, C("pink", 5))
        cv.set(lx_b, 10, C("white", 6))
        cv.set(lx_b, 13, C("pink", 3))

    # 6) Inner Twin High-Output Xenon Strobe Blinders (x=9..13 and x=18..22, y=13..18)
    for sx0, sx1 in ((9, 13), (18, 22)):
        cv.fill_rect(sx0, 13, sx1, 18, C("kuro", 1))
        cv.stroke_rect(sx0, 13, sx1, 18, out_br)
        cv.fill_rect(sx0 + 1, 14, sx1 - 1, 17, C("yellow", 5))
        cv.fill_rect(sx0 + 1, 14, sx0 + 2, 16, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w01-bar-floor.png (48x32, 3x2, Class C, decal=true)
#     Walkable glowing magenta-cyan backlit acrylic club dance floor tiles.
# ---------------------------------------------------------------------------
def gen_bar_floor() -> Canvas:
    cv = Canvas(48, 32)

    # Full 48x32 walkable backlit acrylic dancefloor module (6x4 grid of 8x8px glowing acrylic cells)
    # Color pattern: cyber club checkerboard of cyan, magenta, and electric blue-indigo
    cell_themes = [
        ["teal", "pink", "navy", "teal", "pink", "navy"],
        ["pink", "navy", "teal", "pink", "navy", "teal"],
        ["navy", "teal", "pink", "navy", "teal", "pink"],
        ["teal", "pink", "navy", "teal", "pink", "navy"],
    ]

    for cy_idx in range(4):
        for cx_idx in range(6):
            x0 = cx_idx * 8
            y0 = cy_idx * 8
            theme = cell_themes[cy_idx][cx_idx]

            # 1px dark steel sub-frame around each 8x8 acrylic tile
            for dy in range(8):
                for dx in range(8):
                    x, y = x0 + dx, y0 + dy
                    # Outer panel bevel & 16px tile grid mullions
                    is_mullion = dx in (0, 7) or dy in (0, 7)
                    if is_mullion:
                        if (x in (0, 16, 32) or y in (0, 16)) and not (x == 47 or y == 31):
                            col = C("kuro", 3)  # lit top-left bezel edge
                        else:
                            col = C("kuro", 1)  # dark steel divider
                        cv.set(x, y, col)
                        continue

                    # 6x6 backlit acrylic diffuser interior (dx=1..6, dy=1..6)
                    ring = min(dx - 1, 6 - dx, dy - 1, 6 - dy)  # 0=edge, 1=mid, 2=core
                    diag_sheen = (dx + dy == 5)

                    if theme == "teal":
                        if ring == 0:
                            col = C("glass", 2)
                        elif ring == 1:
                            col = C("glass", 5) if diag_sheen else C("teal", 3)
                        else:
                            col = C("glass", 6) if (dx == 3 and dy == 3) else C("teal", 4)
                    elif theme == "pink":
                        if ring == 0:
                            col = C("pink", 1)
                        elif ring == 1:
                            col = C("pink", 4) if diag_sheen else C("pink", 2)
                        else:
                            col = C("pink", 5) if (dx == 3 and dy == 3) else C("pink", 3)
                    else:  # deep electric blue/indigo cell
                        if ring == 0:
                            col = C("navy", 1)
                        elif ring == 1:
                            col = C("blue", 4) if diag_sheen else C("navy", 3)
                        else:
                            col = C("blue", 5) if (dx == 3 and dy == 3) else C("blue", 3)
                    cv.set(x, y, col)

    # Flush steel corner anchor rivets at 16x16 module corners
    for ry in (0, 16, 31):
        for rx in (0, 16, 32, 47):
            cv.set(rx, ry, C("steel", 4))

    return cv


ITEMS: list[tuple[str, int, int, str, callable]] = [
    ("cp-w01-bar-main.png", 64, 32, "Class A", gen_bar_main),
    ("cp-w01-bar-shelf.png", 48, 48, "Class A", gen_bar_shelf),
    ("cp-w01-bar-dj.png", 64, 32, "Class A", gen_bar_dj),
    ("cp-w01-bar-spk.png", 32, 48, "Class A", gen_bar_spk),
    ("cp-w01-bar-booth.png", 64, 48, "Class A", gen_bar_booth),
    ("cp-w01-bar-tbl.png", 32, 32, "Class A", gen_bar_tbl),
    ("cp-w01-bar-juke.png", 32, 48, "Class A", gen_bar_juke),
    ("cp-w01-bar-pool.png", 64, 32, "Class A", gen_bar_pool),
    ("cp-w01-bar-laser.png", 32, 48, "Class A", gen_bar_laser),
    ("cp-w01-bar-floor.png", 48, 32, "Class C (decal)", gen_bar_floor),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    """Render a 5x2 contact sheet with true 4x NEAREST sprites + 1x native inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 256
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, cls_tag, im) in enumerate(rendered):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(32, 30, 48, 255),
            outline=(65, 66, 87, 255),
        )
        # Subtle checker stage background
        for cy in range(y0 + 28, y0 + cell_h - 10, 16):
            for cx in range(x0 + 10, x0 + cell_w - 14, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, x0 + cell_w - 10), min(cy + 15, y0 + cell_h - 10)],
                        fill=(38, 36, 56, 255),
                    )

        w, h = im.size
        stem = fname[:-4] if fname.endswith(".png") else fname
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {stem} ({w}x{h} {cls_tag})", fill=(228, 224, 226, 255))

        # 4x NEAREST center preview
        im_4x = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im_4x.width) // 2
        py = y0 + 26 + ((cell_h - 34) - im_4x.height) // 2
        sheet.alpha_composite(im_4x, (px, py))

        # 1x native inset box in top-right corner of cell
        ins_w, ins_h = w + 8, h + 8
        ix0 = x0 + cell_w - ins_w - 10
        iy0 = y0 + 28
        draw.rectangle(
            [ix0, iy0, ix0 + ins_w, iy0 + ins_h],
            fill=(20, 18, 31, 255),
            outline=(108, 188, 160, 255),
        )
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for fname, exp_w, exp_h, cls_tag, fn in ITEMS:
        cv = fn()
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise AssertionError(f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}")
        im = cv.save(PIECES_DIR / fname)
        rendered.append((fname, cls_tag, im))
        print(f"Generated {fname:24s} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Built preview sheet -> {preview_path}")


if __name__ == "__main__":
    main()
