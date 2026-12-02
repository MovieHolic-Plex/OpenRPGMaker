#!/usr/bin/env python3
"""
1-Pass Carbon Medium (`object-gen-v2`) generator for `c09_steampunk_stalls` (6 pieces).
Strictly uses `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0 / 255),
material-tinted outlines (`#000000` == 0px), and true 3/4 top-down perspective.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        idx = max(0, min(len(arr) - 1, idx))
        return arr[idx]

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = self.c(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, ramp, idx)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d = dx * dx + dy * dy
                if d <= 0.72:
                    self.px(x, y, "kuro", 0)
                elif d <= 1.0:
                    self.px(x, y, "ink", 0)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.img.save(out, format="PNG")
        return out


# ==============================================================================
# 1. sp-ogv2-stall-fish.png (48x48, 3x3)
# ==============================================================================
def build_stall_fish(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 48, ramps)

    # --- Opaque bottom-right ground shadow ---
    cv.rect(6, 42, 39, 45, "kuro", 0)
    cv.hline(5, 40, 44, "ink", 0)
    cv.hline(7, 39, 46, "ink", 0)
    cv.shadow_oval(41.0, 42.5, 5.5, 3.2)
    cv.shadow_oval(39.0, 44.0, 5.0, 2.2)

    # --- Back stall interior, dark timber wall & shelf (y=15..24) ---
    cv.rect(6, 15, 36, 24, "kuro", 0)
    cv.rect(7, 16, 35, 23, "darkwood", 1)
    for x in range(8, 35, 4):
        cv.vline(x, 16, 23, "darkwood", 0)
    # Back shelf with brine jars & coiled rope
    cv.hline(8, 34, 20, "wood", 3)
    cv.hline(8, 34, 21, "wood", 1)
    # Pickled/salt jars on left-back shelf
    for jx in (10, 14):
        cv.rect(jx, 17, jx + 2, 19, "glass", 3)
        cv.px(jx, 18, "glass", 5)
        cv.hline(jx, jx + 2, 17, "cedar", 4)
    # Coiled dock rope on right-back shelf
    cv.rect(28, 17, 32, 19, "straw", 2)
    cv.hline(29, 31, 17, "straw", 4)
    cv.px(30, 18, "straw", 1)

    # --- Wrought-iron support posts & Victorian scroll brackets ---
    for px_x in (4, 37):
        cv.vline(px_x, 15, 25, "kuro", 1)
        cv.vline(px_x + 1, 15, 25, "steel", 3)
        cv.vline(px_x + 2, 15, 25, "kuro", 0)
        # Brass joint rings
        cv.hline(px_x, px_x + 2, 19, "yellow", 3)
        cv.px(px_x + 1, 19, "yellow", 5)
    # Left iron C-scroll bracket
    cv.hline(7, 10, 16, "kuro", 3)
    cv.px(7, 17, "steel", 3)
    cv.px(8, 17, "kuro", 2)
    cv.px(7, 18, "kuro", 3)
    cv.px(8, 19, "steel", 2)
    # Right iron C-scroll bracket
    cv.hline(33, 36, 16, "kuro", 2)
    cv.px(36, 17, "steel", 2)
    cv.px(35, 17, "kuro", 1)
    cv.px(36, 18, "kuro", 2)
    cv.px(35, 19, "kuro", 2)

    # --- Pitched Burgundy & Cream Striped Draped Canvas Awning (y=1..17) ---
    # Wrought-iron ridge crest bar + brass finials
    cv.hline(5, 38, 2, "kuro", 2)
    cv.hline(6, 37, 1, "kuro", 1)
    for rx in range(8, 36, 5):
        cv.px(rx, 1, "steel", 4)
        cv.px(rx, 2, "yellow", 3)
    # Left & right brass ridge finials
    for fx in (4, 38):
        cv.px(fx, 0, "yellow", 4)
        cv.hline(fx, fx + 1, 1, "yellow", 5)
        cv.px(fx + 1, 1, "yellow", 3)
        cv.hline(fx, fx + 1, 2, "yellow", 2)

    # 3/4 Sloped Canvas Plane (y=3..13, 11px deep)
    for y in range(3, 14):
        t = (y - 3) / 10.0  # 0 at ridge, 1 at eave
        x_left = int(round(4 - 2 * t))     # 4 -> 2
        x_right = int(round(39 + 2 * t))   # 39 -> 41
        span = max(1, x_right - x_left)
        for x in range(x_left, x_right + 1):
            u = (x - x_left) / span
            stripe_f = u * 8.0
            stripe_idx = min(7, int(stripe_f))
            in_stripe = stripe_f - stripe_idx
            is_burgundy = (stripe_idx % 2 == 0)

            # Outer roof edges get material-tinted outline
            if x == x_left or x == x_right:
                if is_burgundy:
                    cv.px(x, y, "maple", 0)
                else:
                    cv.px(x, y, "cream", 0)
                continue

            # Top-left lighting + eave bend highlight at y=12..13
            light_bias = 1 if u < 0.42 else (0 if u < 0.78 else -1)
            if y <= 4:
                base = 4 + max(0, light_bias)
            elif y <= 8:
                base = 3 + light_bias
            elif y <= 11:
                base = 2 + max(-1, light_bias)
            elif y == 12:
                base = 4 + max(0, light_bias)  # front bar bend highlight
            else:
                base = 3 + max(-1, light_bias)

            # Subtle cloth fold seam between stripes
            if in_stripe < 0.14 and stripe_idx > 0:
                base -= 1

            if is_burgundy:
                cv.px(x, y, "maple", max(1, min(5, base)))
            else:
                cv.px(x, y, "cream", max(1, min(6, base + 1)))

    # Draped scalloped canvas valance (y=14..17, x=2..41, 8 stripes of 5px)
    for s in range(8):
        sx0 = 2 + s * 5
        is_burgundy = (s % 2 == 0)
        for dx in range(5):
            x = sx0 + dx
            # Soft curved drape: deeper in center of each stripe
            max_y = 17 if dx in (1, 2, 3) else 16
            for y in range(14, max_y + 1):
                if y == max_y or dx == 0 and s == 0 or dx == 4 and s == 7:
                    cv.px(x, y, "maple" if is_burgundy else "cream", 0)
                elif y == 14:
                    cv.px(x, y, "maple" if is_burgundy else "cream", 1 if is_burgundy else 2)
                else:
                    shade = 2 if dx in (1, 2) else 1
                    if not is_burgundy:
                        shade += 1
                    cv.px(x, y, "maple" if is_burgundy else "cream", shade)

    # --- Hanging Brass Gas Lamp (x=19..23, y=15..22) ---
    cv.px(21, 15, "kuro", 2)
    cv.px(21, 16, "yellow", 2)
    cv.hline(19, 23, 17, "yellow", 3)
    cv.px(20, 17, "yellow", 5)
    cv.px(19, 17, "yellow", 0)
    cv.px(23, 17, "yellow", 0)
    # Glowing gas mantle globe
    cv.rect(19, 18, 23, 20, "orange", 4)
    cv.rect(20, 18, 22, 20, "yellow", 5)
    cv.px(21, 19, "white", 6)
    cv.vline(19, 18, 20, "yellow", 1)
    cv.vline(23, 18, 20, "yellow", 1)
    # Brass bottom cup
    cv.hline(20, 22, 21, "yellow", 2)
    cv.px(21, 21, "yellow", 4)
    cv.px(21, 22, "yellow", 0)

    # --- Wide 3/4 Wooden Ice-Counter (x=3..38, y=24..43) ---
    # 3/4 Counter top oak frame (y=24..33)
    cv.rect(3, 24, 38, 33, "wood", 3)
    cv.hline(3, 38, 24, "wood", 0)
    cv.hline(4, 37, 25, "cedar", 4)
    cv.vline(3, 24, 34, "wood", 0)
    cv.vline(4, 25, 33, "cedar", 4)
    cv.vline(38, 24, 34, "wood", 0)
    cv.vline(37, 25, 33, "wood", 2)
    cv.hline(4, 37, 33, "cedar", 5)
    cv.hline(3, 38, 34, "wood", 2)

    # Brass corner brackets on counter rim
    for bx, by in ((4, 25), (36, 25), (4, 32), (36, 32)):
        cv.rect(bx, by, bx + 1, by + 1, "yellow", 3)
        cv.px(bx, by, "yellow", 5)

    # Crushed ice bed (x=5..36, y=26..32)
    for y in range(26, 33):
        for x in range(5, 37):
            h = (x * 7 + y * 13) % 11
            if h in (0, 1):
                cv.px(x, y, "white", 6)
            elif h in (2, 3, 4):
                cv.px(x, y, "coolwhite", 5)
            elif h in (5, 6, 7):
                cv.px(x, y, "glass", 5)
            elif h in (8, 9):
                cv.px(x, y, "coolwhite", 3)
            else:
                cv.px(x, y, "glass", 4)
    # Inner oak tray dividers
    cv.vline(16, 26, 32, "wood", 2)
    cv.vline(27, 26, 32, "wood", 2)

    # Tray 1 (x=6..15, y=26..32): 3 plump diagonal silver mackerel/herring
    for fx0 in (6, 9, 12):
        # Diagonal fish body from top-right to bottom-left
        cv.px(fx0 + 2, 26, "tile", 2)
        cv.px(fx0 + 3, 26, "kawara", 5)
        cv.px(fx0 + 1, 27, "tile", 3)
        cv.px(fx0 + 2, 27, "kawara", 6)
        cv.px(fx0 + 3, 27, "white", 6)
        cv.px(fx0 + 1, 28, "tile", 2)
        cv.px(fx0 + 2, 28, "kawara", 7)
        cv.px(fx0, 29, "tile", 3)
        cv.px(fx0 + 1, 29, "kawara", 6)
        cv.px(fx0 + 2, 29, "kawara", 4)
        cv.px(fx0, 30, "kuro", 0)  # fish eye
        cv.px(fx0 + 1, 30, "kawara", 5)
        # Forked tail at top-right & ice shadow under fish
        cv.px(fx0 + 3, 25, "kawara", 3)
        cv.px(fx0, 31, "glass", 3)
        cv.px(fx0 + 1, 31, "glass", 2)

    # Tray 2 (x=17..26, y=26..32): Whole sea bream + coral salmon fillets
    # Upper whole sea bream (x=18..25, y=26..28)
    cv.hline(19, 24, 26, "pink", 2)
    cv.hline(18, 25, 27, "kawara", 6)
    cv.px(19, 27, "kuro", 0)  # eye
    cv.px(21, 27, "pink", 4)
    cv.px(25, 26, "red", 3)   # tail fin
    cv.px(25, 28, "red", 2)
    cv.hline(19, 24, 28, "white", 5)
    # Lower 2 rich salmon fillets with fat marbling (x=18..26, y=29..32)
    for sx in (18, 22):
        cv.rect(sx, 29, sx + 3, 31, "red", 4)
        cv.hline(sx, sx + 3, 29, "orange", 4)
        cv.px(sx + 1, 30, "cream", 6)
        cv.px(sx + 3, 30, "cream", 5)
        cv.hline(sx, sx + 3, 31, "red", 2)
        cv.hline(sx, sx + 3, 32, "glass", 2)

    # Tray 3 (x=28..36, y=25..32): Two woven wicker shellfish baskets
    # Basket A (x=28..31, y=26..31) - glossy blue-black mussels
    cv.rect(28, 26, 31, 31, "straw", 2)
    cv.hline(28, 31, 26, "straw", 4)
    cv.hline(28, 31, 31, "cedar", 1)
    cv.rect(29, 27, 30, 30, "navy", 1)
    cv.px(29, 27, "tile", 5)
    cv.px(30, 28, "navy", 3)
    cv.px(29, 29, "navy", 0)
    cv.px(30, 30, "tile", 4)
    # Basket B (x=32..36, y=26..31) - bright red cooked crabs/prawns
    cv.rect(32, 26, 36, 31, "straw", 3)
    cv.hline(32, 36, 26, "straw", 5)
    cv.hline(32, 36, 31, "cedar", 2)
    cv.rect(33, 27, 35, 30, "red", 3)
    cv.px(33, 27, "orange", 5)
    cv.px(35, 28, "red", 5)
    cv.px(34, 29, "cream", 6)
    cv.px(33, 30, "red", 1)

    # Counter Front Apron (x=4..37, y=35..43)
    cv.hline(4, 37, 35, "wood", 0)  # overhang shadow
    for y in range(36, 42):
        for x in range(4, 38):
            if x in (4, 37):
                cv.px(x, y, "wood", 0)
            elif (x - 5) % 4 == 0:
                cv.px(x, y, "wood", 1)  # vertical plank groove
            else:
                tone = 4 if x < 18 else (3 if x < 29 else 2)
                if y == 36:
                    tone = max(1, tone - 1)
                cv.px(x, y, "wood", tone)
    # Wrought-iron tie bar with steel rivets
    cv.hline(5, 36, 39, "kuro", 2)
    for rx in range(7, 36, 6):
        cv.px(rx, 39, "steel", 5)
    # Hanging wooden chalk price slate (x=8..15, y=36..41)
    cv.rect(8, 36, 15, 41, "cedar", 3)
    cv.rect(9, 37, 14, 40, "kuro", 1)
    cv.hline(10, 12, 38, "cream", 5)
    cv.px(13, 38, "orange", 4)
    cv.hline(10, 13, 39, "coolwhite", 4)
    # Heavy base plinth
    cv.hline(4, 37, 42, "darkwood", 2)
    cv.hline(4, 37, 43, "wood", 0)

    # --- Side Wooden Brine Barrel & Front Bucket (x=35..46, y=27..44) ---
    # Tall upright brine barrel (x=37..45, y=27..42)
    for y in range(28, 42):
        x0 = 38 if y in (28, 41) else 37
        x1 = 44 if y in (28, 41) else 45
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, "wood", 0)
            elif x == x0 + 1:
                cv.px(x, y, "cedar", 4)
            elif x <= 41:
                cv.px(x, y, "wood", 4)
            elif x <= 43:
                cv.px(x, y, "wood", 2)
            else:
                cv.px(x, y, "wood", 1)
    cv.hline(38, 44, 42, "wood", 0)
    # Barrel 3/4 elliptical recessed top (x=38..44, y=27..30) filled with ice & fish tails
    cv.hline(39, 43, 27, "wood", 0)
    cv.hline(38, 44, 28, "cedar", 5)
    cv.px(38, 28, "wood", 0)
    cv.px(44, 28, "wood", 0)
    cv.rect(39, 29, 43, 30, "coolwhite", 4)
    cv.px(40, 29, "white", 6)
    cv.px(41, 28, "kawara", 6)  # salted herring tail sticking up
    cv.px(42, 27, "tile", 3)
    cv.px(42, 29, "glass", 4)
    cv.hline(38, 44, 31, "cedar", 3)
    cv.px(38, 31, "wood", 0)
    cv.px(44, 31, "wood", 0)
    # Barrel iron hoops with brass rivets
    for hy in (33, 38):
        cv.hline(37, 45, hy, "kuro", 2)
        cv.px(37, hy, "kuro", 0)
        cv.px(45, hy, "kuro", 0)
        cv.px(39, hy, "yellow", 4)
        cv.px(42, hy, "steel", 4)

    # Smaller front wooden fish tub (x=34..41, y=36..44)
    cv.hline(35, 40, 36, "wood", 0)
    cv.hline(34, 41, 37, "cedar", 5)
    cv.px(34, 37, "wood", 0)
    cv.px(41, 37, "wood", 0)
    cv.rect(35, 38, 40, 38, "glass", 4)
    cv.px(36, 38, "white", 6)
    cv.px(38, 38, "red", 4)  # red snapper/crab in tub
    cv.hline(35, 40, 39, "cedar", 3)
    for y in range(39, 44):
        for x in range(34, 42):
            if x in (34, 41):
                cv.px(x, y, "wood", 0)
            elif y == 41:
                cv.px(x, y, "yellow", 3 if x < 38 else 1)  # brass tub band
            else:
                cv.px(x, y, "cedar" if x < 37 else "wood", 4 if x < 37 else (3 if x < 39 else 1))
    cv.hline(35, 40, 44, "wood", 0)

    return cv.save("sp-ogv2-stall-fish.png")


# ==============================================================================
# 2. sp-ogv2-stall-fruit.png (48x48, 3x3)
# ==============================================================================
def build_stall_fruit(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 48, ramps)

    # --- Ground shadow ---
    cv.rect(5, 42, 44, 45, "kuro", 0)
    cv.hline(4, 45, 44, "ink", 0)
    cv.hline(6, 44, 46, "ink", 0)
    cv.shadow_oval(8.0, 44.0, 5.2, 2.2)

    # --- Back shaded greengrocer interior & leafy shelf (y=15..23) ---
    cv.rect(7, 15, 40, 23, "kuro", 0)
    cv.rect(8, 16, 39, 22, "green", 0)
    cv.hline(8, 39, 20, "wood", 3)
    cv.hline(8, 39, 21, "wood", 1)
    # Leafy cabbages & wicker hampers on back shelf
    for cx in (10, 14, 18):
        cv.rect(cx, 17, cx + 2, 19, "foliage", 3)
        cv.px(cx, 17, "foliage", 5)
        cv.px(cx + 2, 19, "foliage", 1)
    cv.rect(23, 17, 28, 19, "straw", 3)
    cv.hline(23, 28, 17, "straw", 5)

    # --- Brass & Cast-Iron Fluted Pillars + Brass Scroll Brackets ---
    for px_x in (5, 41):
        cv.vline(px_x, 15, 25, "green", 0)
        cv.vline(px_x + 1, 15, 25, "green", 2)
        cv.hline(px_x, px_x + 1, 18, "yellow", 4)
        cv.hline(px_x, px_x + 1, 22, "yellow", 3)
    # Brass scroll brackets under eave
    cv.hline(7, 9, 16, "yellow", 3)
    cv.px(7, 17, "yellow", 4)
    cv.px(8, 18, "yellow", 2)
    cv.hline(38, 40, 16, "yellow", 2)
    cv.px(40, 17, "yellow", 3)
    cv.px(39, 18, "yellow", 1)

    # --- Scalloped Emerald-and-Cream Brass-Trimmed Awning (y=1..17, x=3..44) ---
    # Ornate Victorian brass crest rail & finials
    cv.hline(6, 41, 2, "yellow", 3)
    for bx in range(8, 40, 4):
        cv.px(bx, 1, "yellow", 4)
        cv.px(bx, 2, "yellow", 5)
    # Center brass crest ornament
    cv.hline(22, 25, 1, "yellow", 4)
    cv.hline(23, 24, 0, "yellow", 5)
    # Left & right brass ball finials
    for fx in (5, 41):
        cv.px(fx, 0, "yellow", 5)
        cv.hline(fx, fx + 1, 1, "yellow", 4)
        cv.px(fx + 1, 2, "yellow", 1)

    # 3/4 Sloped Emerald & Cream Cloth Roof (y=3..12)
    for y in range(3, 13):
        t = (y - 3) / 9.0
        x_left = int(round(5 - 2 * t))    # 5 -> 3
        x_right = int(round(42 + 2 * t))  # 42 -> 44
        span = max(1, x_right - x_left)
        for x in range(x_left, x_right + 1):
            u = (x - x_left) / span
            stripe_f = u * 7.0
            stripe_idx = min(6, int(stripe_f))
            in_stripe = stripe_f - stripe_idx
            is_emerald = (stripe_idx % 2 == 0)

            if x in (x_left, x_right):
                cv.px(x, y, "green" if is_emerald else "cream", 0)
                continue

            light_bias = 1 if u < 0.45 else (0 if u < 0.8 else -1)
            if y <= 5:
                base = 4 + max(0, light_bias)
            elif y <= 9:
                base = 3 + light_bias
            else:
                base = 2 + max(-1, light_bias)

            if in_stripe < 0.14 and stripe_idx > 0:
                base -= 1

            if is_emerald:
                cv.px(x, y, "green", max(1, min(5, base)))
            else:
                cv.px(x, y, "cream", max(2, min(6, base + 1)))

    # Gleaming brass front eave piping bar (y=13, x=3..44)
    for x in range(3, 45):
        if x in (3, 44):
            cv.px(x, 13, "yellow", 0)
        elif x < 24:
            cv.px(x, 13, "yellow", 4 if x % 3 != 0 else 5)
        else:
            cv.px(x, 13, "yellow", 3 if x % 4 != 0 else 4)

    # Rounded Scalloped Fringe (y=14..17, 7 scallops x 6px across x=3..44)
    for s in range(7):
        sx0 = 3 + s * 6
        is_emerald = (s % 2 == 0)
        ramp = "green" if is_emerald else "cream"
        for dx in range(6):
            x = sx0 + dx
            if dx in (0, 5):
                max_y = 15
            elif dx in (1, 4):
                max_y = 16
            else:
                max_y = 17
            for y in range(14, max_y + 1):
                if y == max_y or (s == 0 and dx == 0) or (s == 6 and dx == 5):
                    cv.px(x, y, ramp, 0)
                elif y == 14:
                    cv.px(x, y, ramp, 2 if is_emerald else 3)
                else:
                    cv.px(x, y, ramp, (3 if dx in (1, 2) else 2) + (0 if is_emerald else 1))
        # Tiny brass tassel bead between scallops
        if s < 6:
            cv.px(sx0 + 5, 16, "yellow", 3)

    # --- Brass Hanging Balance Scale (x=31..40, y=16..26) ---
    cv.vline(35, 16, 18, "yellow", 3)
    cv.px(35, 17, "yellow", 5)
    cv.hline(32, 38, 18, "yellow", 4)
    cv.px(32, 18, "yellow", 5)
    cv.px(38, 18, "yellow", 2)
    # Scale chains
    for cy in range(19, 23):
        cv.px(32, cy, "straw", 3)
        cv.px(34, cy, "straw", 2)
        cv.px(36, cy, "straw", 3)
        cv.px(38, cy, "straw", 2)
    # Left brass pan (y=23..24) with red apple & golden pear
    cv.px(32, 22, "red", 4)
    cv.px(33, 22, "yellow", 4)
    cv.hline(31, 34, 23, "yellow", 4)
    cv.px(31, 23, "yellow", 5)
    cv.hline(32, 33, 24, "yellow", 1)
    # Right brass pan (y=24..25, slightly lower) with brass weights
    cv.px(38, 23, "straw", 2)
    cv.px(36, 23, "straw", 3)
    cv.px(37, 23, "steel", 5)  # weight
    cv.hline(36, 39, 24, "yellow", 4)
    cv.px(36, 24, "yellow", 5)
    cv.hline(37, 38, 25, "yellow", 1)

    # --- Helper for tight 3/4 fruit clusters ---
    def draw_fruit_ball(fx: int, fy: int, ramp: str, hi_ramp: str, hi_idx: int) -> None:
        cv.px(fx, fy, hi_ramp, hi_idx)
        cv.px(fx + 1, fy, ramp, 4)
        cv.px(fx, fy + 1, ramp, 3)
        cv.px(fx + 1, fy + 1, ramp, 1)

    # --- Tiered Wooden Crates Brimming with Produce (x=4..43, y=22..35) ---
    # Upper Tier Frame (x=6..30, y=22..28)
    cv.rect(6, 22, 30, 28, "wood", 1)
    cv.hline(6, 30, 22, "wood", 0)
    cv.hline(7, 29, 23, "cedar", 5)
    cv.vline(6, 22, 28, "wood", 0)
    cv.vline(30, 22, 28, "wood", 0)
    cv.vline(14, 23, 28, "cedar", 3)
    cv.vline(22, 23, 28, "cedar", 3)

    # Upper Crate 1 (x=7..13, y=23..27): Glossy Red Apples
    for fy in (23, 25):
        for fx in (7, 9, 11):
            draw_fruit_ball(fx, fy, "red", "cream", 6)
    cv.px(8, 23, "foliage", 5)
    cv.px(12, 25, "foliage", 4)

    # Upper Crate 2 (x=15..21, y=23..27): Golden-Green Bartlett Pears
    for fy in (23, 25):
        for fx in (15, 17, 19):
            draw_fruit_ball(fx, fy, "foliage", "yellow", 5)
    cv.px(16, 24, "yellow", 4)
    cv.px(20, 26, "moss", 4)

    # Upper Crate 3 (x=23..29, y=23..27): Bright Lemons / Golden Quinces
    for fy in (23, 25):
        for fx in (23, 25, 27):
            draw_fruit_ball(fx, fy, "yellow", "white", 6)
    cv.px(24, 23, "foliage", 4)

    # Lower Wide Tier Frame + Scale Countertop (x=4..43, y=28..35)
    cv.rect(4, 28, 43, 35, "wood", 1)
    cv.hline(4, 43, 28, "cedar", 4)
    cv.px(4, 28, "wood", 0)
    cv.px(43, 28, "wood", 0)
    cv.vline(4, 28, 35, "wood", 0)
    cv.vline(5, 29, 34, "cedar", 5)
    cv.vline(43, 28, 35, "wood", 0)
    cv.vline(42, 29, 34, "wood", 2)
    # Crate dividers
    for dx in (14, 24, 33):
        cv.vline(dx, 28, 34, "cedar", 4)
        cv.px(dx, 34, "yellow", 4)  # brass tack
    cv.hline(5, 42, 34, "cedar", 5)
    cv.hline(4, 43, 35, "yellow", 3)  # Victorian brass counter trim rail!
    cv.px(4, 35, "yellow", 0)
    cv.px(43, 35, "yellow", 0)

    # Lower Crate 1 (x=6..13, y=29..33): Vibrant Oranges
    for fy in (29, 31):
        for fx in (6, 8, 10, 12):
            if fx + 1 <= 13:
                draw_fruit_ball(fx, fy, "orange", "yellow", 5)
    cv.px(7, 29, "foliage", 5)
    cv.px(11, 31, "foliage", 4)

    # Lower Crate 2 (x=15..23, y=29..33): Crisp Green Apples & Purple Grapes
    for fy in (29, 31):
        for fx in (15, 17):
            draw_fruit_ball(fx, fy, "green", "foliage", 6)
    # Lush purple-burgundy grape bunches on right half of crate 2
    for gy in range(29, 34):
        for gx in range(19, 24):
            tone = 3 if (gx + gy) % 2 == 0 else 1
            cv.px(gx, gy, "maple", tone)
    cv.px(20, 29, "pink", 4)
    cv.px(22, 30, "pink", 3)
    cv.px(19, 30, "foliage", 5)

    # Lower Crate 3 (x=25..32, y=29..33): Ruby Apples & Peaches
    for fy in (29, 31):
        for fx in (25, 27, 29, 31):
            if fx + 1 <= 32:
                ramp = "red" if (fx + fy) % 4 == 0 else "orange"
                draw_fruit_ball(fx, fy, ramp, "pink", 5)

    # Right Countertop under Scale (x=34..41, y=29..33): Polished oak deck, paper bags & fruit
    cv.rect(34, 29, 41, 33, "cedar", 3)
    cv.hline(34, 41, 29, "cedar", 4)
    # Stack of kraft paper bags
    cv.rect(38, 30, 41, 32, "cream", 3)
    cv.hline(38, 41, 30, "cream", 5)
    # Two apples waiting to be weighed
    draw_fruit_ball(35, 31, "red", "cream", 6)

    # --- Victorian Emerald-Panelled Stall Base (x=5..42, y=36..43) ---
    cv.hline(5, 42, 36, "wood", 0)
    cv.rect(5, 37, 42, 42, "wood", 2)
    cv.vline(5, 36, 43, "wood", 0)
    cv.vline(42, 36, 43, "wood", 0)
    # Three recessed dark emerald panels with brass corner studs
    for p0, p1 in ((7, 17), (19, 29), (31, 40)):
        cv.rect(p0, 37, p1, 41, "green", 1)
        cv.hline(p0, p1, 37, "green", 0)
        cv.vline(p0, 37, 41, "green", 0)
        cv.hline(p0 + 1, p1, 41, "green", 2)
        cv.px(p0 + 1, 38, "yellow", 3)
        cv.px(p1 - 1, 38, "yellow", 2)
    cv.hline(5, 42, 42, "darkwood", 2)
    cv.hline(5, 42, 43, "wood", 0)

    # --- Front-Left Street Wicker Basket Overflowing with Apples & Oranges (x=3..12, y=36..44) ---
    cv.hline(4, 11, 36, "wood", 0)
    # Fruit heaped in basket mouth (y=36..38)
    draw_fruit_ball(5, 36, "orange", "yellow", 5)
    draw_fruit_ball(7, 36, "red", "cream", 6)
    draw_fruit_ball(9, 36, "orange", "yellow", 5)
    cv.px(6, 36, "foliage", 5)
    # Woven rim (y=38..39)
    cv.hline(3, 12, 38, "straw", 4)
    cv.px(3, 38, "wood", 0)
    cv.px(12, 38, "wood", 0)
    cv.hline(3, 12, 39, "cedar", 3)
    cv.px(3, 39, "wood", 0)
    cv.px(12, 39, "wood", 0)
    # Woven tapered wicker body (y=40..43)
    for y in range(40, 44):
        x0 = 4 if y >= 42 else 3
        x1 = 11 if y >= 42 else 12
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, "wood", 0)
            else:
                weave = 4 if (x + y) % 2 == 0 else 2
                if x >= 9:
                    weave = max(1, weave - 1)
                cv.px(x, y, "straw", weave)
    cv.hline(4, 11, 44, "wood", 0)

    return cv.save("sp-ogv2-stall-fruit.png")


# ==============================================================================
# 3. sp-ogv2-hydrant.png (16x16, 1x1)
# ==============================================================================
def build_hydrant(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 16, ramps)

    # Ground shadow (bottom-right)
    cv.rect(5, 13, 13, 14, "kuro", 0)
    cv.hline(6, 12, 15, "ink", 0)
    cv.px(14, 13, "ink", 0)
    cv.px(14, 14, "ink", 0)

    # Octagonal cast-iron base flange (y=12..14, x=3..12)
    cv.hline(4, 11, 12, "steel", 3)
    cv.px(4, 12, "kuro", 0)
    cv.px(5, 12, "steel", 5)  # left sunlit bevel + bolt
    cv.px(6, 12, "steel", 4)
    cv.px(9, 12, "steel", 4)  # right bolt
    cv.px(11, 12, "kuro", 0)
    cv.hline(3, 12, 13, "kuro", 2)
    cv.px(3, 13, "kuro", 0)
    cv.px(4, 13, "steel", 3)
    cv.px(11, 13, "kuro", 1)
    cv.px(12, 13, "kuro", 0)
    cv.hline(4, 11, 14, "kuro", 0)

    # Crimson ribbed cylindrical iron body (y=6..11, x=5..10)
    for y in range(6, 12):
        cv.px(5, y, "maple", 0)
        cv.px(6, y, "red", 4)      # sunlit left rib
        cv.px(7, y, "red", 3)      # mid crimson
        cv.px(8, y, "maple", 2)    # vertical flute groove
        cv.px(9, y, "red", 2)      # right rib
        cv.px(10, y, "maple", 0)

    # Front central brass steamer boss (x=6..9, y=7..9)
    cv.hline(7, 8, 7, "yellow", 4)
    cv.px(6, 8, "yellow", 4)
    cv.px(7, 8, "yellow", 5)
    cv.px(8, 8, "yellow", 3)
    cv.px(9, 8, "yellow", 1)
    cv.hline(7, 8, 9, "yellow", 2)

    # Twin side brass nozzle caps (y=6..9) + tiny chain loops
    # Left brass nozzle (x=2..4, y=6..9)
    cv.hline(3, 4, 6, "yellow", 0)
    cv.px(2, 7, "yellow", 0)
    cv.px(3, 7, "yellow", 5)
    cv.px(4, 7, "yellow", 4)
    cv.px(2, 8, "yellow", 0)
    cv.px(3, 8, "yellow", 3)
    cv.px(4, 8, "yellow", 2)
    cv.hline(3, 4, 9, "yellow", 0)
    cv.px(4, 10, "kuro", 2)  # chain link

    # Right brass nozzle (x=11..13, y=6..9)
    cv.hline(11, 12, 6, "yellow", 0)
    cv.px(11, 7, "yellow", 3)
    cv.px(12, 7, "yellow", 4)
    cv.px(13, 7, "yellow", 0)
    cv.px(11, 8, "yellow", 2)
    cv.px(12, 8, "yellow", 2)
    cv.px(13, 8, "yellow", 0)
    cv.hline(11, 12, 9, "yellow", 0)
    cv.px(11, 10, "kuro", 1)  # chain link

    # Wide bolted bonnet flange (y=4..5, x=4..11)
    cv.hline(4, 11, 4, "kuro", 1)
    cv.px(4, 4, "kuro", 0)
    cv.px(5, 4, "yellow", 5)  # brass bolt
    cv.px(6, 4, "steel", 4)
    cv.px(7, 4, "yellow", 4)  # brass bolt
    cv.px(8, 4, "steel", 3)
    cv.px(9, 4, "yellow", 3)  # brass bolt
    cv.px(10, 4, "kuro", 2)
    cv.px(11, 4, "kuro", 0)
    cv.hline(4, 11, 5, "kuro", 2)
    cv.px(4, 5, "kuro", 0)
    cv.px(5, 5, "kuro", 3)
    cv.px(11, 5, "kuro", 0)

    # Domed crimson top cap (y=2..3, x=5..10) + apex brass operating nut (y=0..1)
    cv.hline(6, 9, 2, "maple", 0)
    cv.px(6, 2, "red", 5)
    cv.px(7, 2, "red", 4)
    cv.px(8, 2, "red", 3)
    cv.px(9, 2, "maple", 1)

    cv.px(5, 3, "maple", 0)
    cv.px(6, 3, "red", 5)
    cv.px(7, 3, "red", 4)
    cv.px(8, 3, "red", 2)
    cv.px(9, 3, "maple", 1)
    cv.px(10, 3, "maple", 0)

    # Apex brass pentagon nut
    cv.hline(7, 8, 0, "yellow", 0)
    cv.px(6, 1, "yellow", 0)
    cv.px(7, 1, "yellow", 5)
    cv.px(8, 1, "yellow", 3)
    cv.px(9, 1, "yellow", 0)

    return cv.save("sp-ogv2-hydrant.png")


# ==============================================================================
# 4. sp-ogv2-drill-press.png (16x32, 1x2)
# ==============================================================================
def build_drill_press(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)

    # --- Opaque bottom-right ground shadow ---
    cv.rect(4, 28, 14, 30, "kuro", 0)
    cv.hline(5, 13, 31, "ink", 0)
    cv.vline(15, 28, 30, "ink", 0)

    # --- Stepped bolted cast-iron baseplate in 3/4 view (x=2..13, y=25..30) ---
    # 3/4 Sunlit top base deck (y=25..28)
    cv.rect(2, 25, 12, 28, "steel", 3)
    cv.hline(2, 12, 25, "kuro", 0)
    cv.vline(2, 25, 29, "kuro", 0)
    cv.vline(13, 26, 29, "kuro", 0)
    cv.hline(3, 11, 26, "steel", 4)
    cv.px(3, 26, "yellow", 4)   # front-left bolt
    cv.px(11, 26, "yellow", 3)  # rear-right bolt
    # Dark machined T-slots on baseplate
    cv.hline(6, 10, 27, "kuro", 1)
    cv.hline(6, 10, 28, "steel", 4)
    cv.px(3, 28, "yellow", 4)
    cv.px(11, 28, "yellow", 3)
    # Stepped vertical iron base curb (y=29..30)
    cv.hline(3, 12, 29, "kuro", 2)
    cv.px(3, 29, "steel", 3)
    cv.px(4, 29, "steel", 3)
    cv.hline(2, 13, 30, "kuro", 0)

    # --- Heavy cylindrical cast-iron column (x=3..6, y=6..26) ---
    for y in range(6, 27):
        cv.px(3, y, "kuro", 0)
        cv.px(4, y, "steel", 4)   # sunlit left column highlight
        cv.px(5, y, "kuro", 3)    # mid iron
        cv.px(6, y, "kuro", 1)    # right shadow
    # Brass lubrication collars on column
    for cy in (12, 23):
        cv.px(3, cy, "yellow", 0)
        cv.px(4, cy, "yellow", 5)
        cv.px(5, cy, "yellow", 3)
        cv.px(6, cy, "yellow", 1)

    # --- 3/4 Round Slotted Worktable Plate (x=2..13, y=18..22) ---
    # Cast-iron swing bracket under table
    cv.hline(5, 8, 22, "kuro", 2)
    cv.px(6, 23, "kuro", 1)
    # 3/4 elliptical table top (y=18..20) + front vertical lip (y=21)
    cv.hline(5, 11, 18, "kuro", 0)
    cv.hline(3, 12, 19, "steel", 4)
    cv.px(3, 19, "kuro", 0)
    cv.px(4, 19, "steel", 5)
    cv.px(8, 19, "kuro", 0)    # center drill bore
    cv.px(10, 19, "kuro", 1)   # radial T-slot
    cv.px(12, 19, "kuro", 0)

    cv.hline(3, 12, 20, "steel", 5)
    cv.px(3, 20, "kuro", 0)
    cv.px(6, 20, "kuro", 1)    # radial T-slot
    cv.px(9, 20, "steel", 3)
    cv.px(11, 20, "steel", 2)
    cv.px(12, 20, "kuro", 0)

    # Front rim of round table
    cv.hline(4, 11, 21, "kuro", 2)
    cv.px(4, 21, "kuro", 0)
    cv.px(5, 21, "steel", 3)
    cv.px(11, 21, "kuro", 0)

    # --- Rear Drive Pulley & Leather Belt (x=1..3, y=3..7) ---
    cv.vline(1, 4, 6, "kuro", 0)
    cv.vline(2, 3, 7, "steel", 3)
    cv.px(2, 4, "steel", 5)
    cv.hline(3, 5, 4, "wood", 4)  # leather belt upper
    cv.hline(3, 5, 6, "wood", 2)  # leather belt lower

    # --- Curved Cast-Iron Upper Headstock Arch (x=3..10, y=3..9) ---
    cv.rect(4, 4, 9, 8, "kuro", 2)
    cv.hline(4, 9, 3, "kuro", 0)
    cv.hline(4, 7, 4, "steel", 4)
    cv.px(5, 2, "yellow", 5)  # brass oil cup finial
    cv.px(5, 3, "yellow", 3)
    cv.hline(6, 9, 9, "kuro", 1)

    # --- Top Interlocking Brass Bevel Gears (x=6..11, y=1..5) ---
    # Horizontal brass crown bevel gear (x=6..10, y=1..3)
    cv.hline(7, 9, 0, "yellow", 0)
    cv.px(6, 1, "yellow", 0)
    cv.px(7, 1, "yellow", 5)
    cv.px(8, 1, "yellow", 3)
    cv.px(9, 1, "yellow", 5)  # gear tooth glint
    cv.px(10, 1, "yellow", 0)
    cv.px(6, 2, "yellow", 4)
    cv.px(7, 2, "yellow", 2)  # gear tooth shadow
    cv.px(8, 2, "yellow", 5)  # gear tooth glint
    cv.px(9, 2, "yellow", 2)
    cv.px(10, 2, "yellow", 3)
    # Meshing side bevel pinion (x=9..11, y=3..5)
    cv.px(9, 3, "orange", 4)
    cv.px(10, 3, "yellow", 5)
    cv.px(11, 3, "yellow", 0)
    cv.px(9, 4, "orange", 3)
    cv.px(10, 4, "orange", 5)
    cv.px(11, 4, "yellow", 0)
    cv.px(10, 5, "yellow", 2)

    # --- Spindle, Brass Quill Sleeve, Chuck & Steel Twist Drill Bit (x=7..9, y=9..17) ---
    # Brass quill sleeve
    cv.rect(7, 9, 9, 11, "yellow", 3)
    cv.vline(7, 9, 11, "yellow", 5)
    cv.vline(9, 9, 11, "yellow", 1)
    # Heavy steel drill chuck (y=12..14)
    cv.rect(7, 12, 9, 14, "kuro", 3)
    cv.vline(7, 12, 14, "steel", 5)
    cv.vline(9, 12, 14, "kuro", 0)
    cv.hline(7, 9, 13, "kuro", 1)
    # Sharp spiral steel drill bit (x=8, y=15..17)
    cv.px(8, 15, "steel", 6)
    cv.px(8, 16, "steel", 3)
    cv.px(8, 17, "steel", 6)

    # --- Side Spoked Brass & Iron Handwheel (x=10..15, y=5..11) ---
    # Clear spoked wheel with transparent gaps between spokes
    cv.hline(11, 13, 5, "yellow", 4)
    cv.px(10, 6, "yellow", 4)
    cv.px(14, 6, "yellow", 2)
    cv.px(10, 7, "yellow", 5)
    cv.px(12, 7, "steel", 4)   # top spoke
    cv.px(14, 7, "yellow", 3)

    cv.px(10, 8, "yellow", 3)
    cv.px(11, 8, "steel", 4)   # left spoke
    cv.px(12, 8, "yellow", 5)  # center brass hub
    cv.px(13, 8, "steel", 3)   # right spoke
    cv.px(14, 8, "yellow", 2)
    cv.px(15, 8, "wood", 4)    # wooden crank handle knob

    cv.px(10, 9, "yellow", 3)
    cv.px(12, 9, "steel", 3)   # bottom spoke
    cv.px(14, 9, "yellow", 1)
    cv.px(15, 9, "wood", 2)

    cv.px(10, 10, "yellow", 2)
    cv.px(14, 10, "yellow", 0)
    cv.hline(11, 13, 11, "yellow", 0)
    cv.px(12, 11, "yellow", 2)

    return cv.save("sp-ogv2-drill-press.png")


# ==============================================================================
# 5. sp-ogv2-barrels.png (32x32, 2x2)
# ==============================================================================
def build_barrels(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)

    # --- Continuous opaque bottom-right ground shadow ---
    cv.shadow_oval(12.0, 28.0, 9.0, 2.8)
    cv.shadow_oval(23.5, 26.0, 7.2, 3.2)
    cv.rect(6, 26, 28, 29, "kuro", 0)
    cv.hline(5, 21, 30, "ink", 0)
    cv.hline(18, 30, 28, "ink", 0)

    # ==========================================================================
    # Helper: Upright 3/4 Barrel with recessed circular/elliptical stave top
    # ==========================================================================
    def draw_upright_barrel(
        cx: int,
        top_y: int,
        bot_y: int,
        wood_ramp: str,
        hi_ramp: str,
        hoop_mode: str,
        bung_offset: int,
    ) -> None:
        # Bulging barrel body from top_y+3 .. bot_y
        mid_y = (top_y + 3 + bot_y) / 2.0
        half_h = max(1.0, (bot_y - (top_y + 3)) / 2.0)

        for y in range(top_y + 3, bot_y + 1):
            # Subtle convex stave bulge: 6px radius at ends, 7px at belly
            ny = abs(y - mid_y) / half_h
            rx = 6 if ny > 0.68 else 7
            if y == bot_y:
                rx = 5
            x0, x1 = cx - rx, cx + rx

            for x in range(x0, x1 + 1):
                dx = x - cx
                # Curved bottom outline
                if y == bot_y or (y == bot_y - 1 and abs(dx) >= rx - 1):
                    cv.px(x, y, wood_ramp, 0)
                    continue
                if x in (x0, x1):
                    cv.px(x, y, wood_ramp, 0)
                    continue

                # Vertical stave grooves every 3px
                is_seam = (dx in (-3, 0, 3))
                if dx <= -4:
                    cv.px(x, y, hi_ramp, 4 if not is_seam else 3)
                elif dx <= -1:
                    cv.px(x, y, hi_ramp if dx == -2 else wood_ramp, 5 if not is_seam else 3)
                elif dx <= 2:
                    cv.px(x, y, wood_ramp, 4 if not is_seam else 2)
                elif dx <= 4:
                    cv.px(x, y, wood_ramp, 2 if not is_seam else 1)
                else:
                    cv.px(x, y, wood_ramp, 1)

        # Two curved riveted hoops (dipping 1px in the middle for 3/4 cylinder perspective)
        h1_y = top_y + 7
        h2_y = bot_y - 5
        for base_hy in (h1_y, h2_y):
            for dx in range(-7, 8):
                x = cx + dx
                hy = base_hy + (1 if abs(dx) <= 3 else 0)
                if abs(dx) == 7:
                    cv.px(x, hy, "yellow" if hoop_mode == "brass" else "kuro", 0)
                    cv.px(x, hy + 1, "yellow" if hoop_mode == "brass" else "kuro", 0)
                    continue
                if hoop_mode == "brass":
                    tone = 5 if dx in (-5, -4) else (4 if dx < 0 else (3 if dx <= 3 else 1))
                    cv.px(x, hy, "yellow", tone)
                    cv.px(x, hy + 1, "yellow", max(0, tone - 2))
                    if dx in (-4, 0, 4):
                        cv.px(x, hy, "white", 6)  # bright brass rivet glint
                else:
                    tone = 4 if dx in (-5, -4) else (3 if dx < 0 else (2 if dx <= 3 else 1))
                    cv.px(x, hy, "steel" if tone >= 4 else "kuro", tone)
                    cv.px(x, hy + 1, "kuro", max(0, tone - 2))
                    if dx in (-4, 0, 4):
                        cv.px(x, hy, "yellow", 4)  # brass rivet on iron hoop

        # 3/4 Elliptical Recessed Stave Top (height = 6px: top_y .. top_y+5)
        for dy in range(6):
            y = top_y + dy
            rx = 4 if dy in (0, 5) else (5 if dy in (1, 4) else 6)
            for dx in range(-rx, rx + 1):
                x = cx + dx
                # Outer contour of chime
                if dy == 0 or abs(dx) == rx:
                    cv.px(x, y, wood_ramp, 0)
                # Raised sunlit chime rim (dy==1 top inner bevel, dy==5 front chime lip)
                elif dy == 5:
                    cv.px(x, y, hi_ramp if dx < 0 else wood_ramp, 4 if dx < 0 else 2)
                elif dy == 1:
                    cv.px(x, y, hi_ramp, 5 if dx <= 1 else 4)
                elif abs(dx) == rx - 1:
                    cv.px(x, y, hi_ramp if dx < 0 else wood_ramp, 5 if dx < 0 else 3)
                # Recessed flat planked barrel head (dy in 2..4)
                else:
                    if dy == 2 and dx <= 1:
                        cv.px(x, y, "darkwood", 1)  # recessed north-west rim shadow
                    elif dy == 3:
                        cv.px(x, y, wood_ramp, 3)   # horizontal head plank seam
                    else:
                        cv.px(x, y, hi_ramp if dx < 0 else wood_ramp, 4)

        # Bung plug on recessed barrel head
        bx, by = cx + bung_offset, top_y + 3
        cv.px(bx, by, "darkwood", 0)
        cv.px(bx + 1, by, "yellow", 4)  # brass bung collar

    # 1) Back-Left Upright Oak & Brass Barrel (cx=9, y=2..22)
    draw_upright_barrel(9, 2, 22, "wood", "cedar", "brass", 1)

    # 2) Back-Right / Mid-Right Upright Seasoned Oak & Iron/Brass Barrel (cx=22, y=6..26)
    draw_upright_barrel(22, 6, 26, "wood", "cedar", "iron", -1)
    # Extra brass pressure fitting on Barrel 2's head
    cv.px(24, 8, "yellow", 5)
    cv.px(24, 9, "orange", 3)

    # 3) Front-Left Tilted / Horizontal Barrel on Wooden Chocks (x=2..19, y=16..29)
    # Wooden chock wedges under belly
    cv.rect(5, 28, 7, 29, "cedar", 3)
    cv.px(5, 28, "cedar", 5)
    cv.rect(12, 28, 14, 29, "wood", 3)

    # Horizontal barrel body (x=2..15, y=16..28) curving into 3/4 front-right head (x=12..19, y=18..29)
    for x in range(2, 16):
        # Slight downward tilt toward right (+1px) and convex belly around x=8..10
        tilt = 1 if x >= 9 else 0
        bulge = 1 if 6 <= x <= 12 else 0
        y0 = 17 + tilt - bulge
        y1 = 27 + tilt + (1 if 7 <= x <= 13 else 0)
        if x == 2:
            y0, y1 = 19, 25
        elif x == 3:
            y0, y1 = 18, 26

        is_hoop = x in (5, 6, 10, 11)
        for y in range(y0, y1 + 1):
            if y in (y0, y1) or x == 2:
                cv.px(x, y, "yellow" if is_hoop else "wood", 0)
                continue

            rel_y = (y - y0) / max(1, (y1 - y0))
            if is_hoop:
                # Riveted brass vertical bands
                tone = 5 if rel_y < 0.3 else (4 if rel_y < 0.55 else (2 if rel_y < 0.8 else 1))
                cv.px(x, y, "yellow", tone)
                if x in (5, 10) and y in (y0 + 2, y0 + 5, y0 + 8):
                    cv.px(x, y, "white", 6)  # rivet glint
            else:
                # Horizontal oak staves with sunlit upper curve
                is_seam = (y - y0) in (3, 6, 9)
                if rel_y < 0.28:
                    cv.px(x, y, "cedar", 5 if not is_seam else 3)
                elif rel_y < 0.55:
                    cv.px(x, y, "cedar" if not is_seam else "wood", 4 if not is_seam else 2)
                elif rel_y < 0.8:
                    cv.px(x, y, "wood", 3 if not is_seam else 1)
                else:
                    cv.px(x, y, "darkwood", 2)

    # 3/4 Foreshortened Elliptical Front-Right Barrel Head (x=12..19, y=18..29)
    head_cx, head_cy = 15.5, 23.5
    for y in range(18, 30):
        for x in range(12, 20):
            dx = (x - head_cx) / 3.6
            dy = (y - head_cy) / 5.6
            d = dx * dx + dy * dy
            if d > 1.05:
                continue
            elif d > 0.76:
                # Outer chime outline & sunlit bevel
                if x <= 14 and y <= 22:
                    cv.px(x, y, "cedar", 5)
                elif d > 0.90:
                    cv.px(x, y, "wood", 0)
                else:
                    cv.px(x, y, "cedar" if y < 24 else "wood", 4 if y < 24 else 2)
            else:
                # Recessed front head with inner rim shadow on left/top
                if x <= 14 or y <= 20:
                    cv.px(x, y, "darkwood", 1)
                elif x == 16:
                    cv.px(x, y, "wood", 2)  # vertical plank seam
                else:
                    cv.px(x, y, "wood", 4 if y < 25 else 3)

    # Upper vent cork + protruding brass tap/spigot on front barrel head!
    cv.px(15, 21, "darkwood", 0)
    # Brass spigot (x=15..19, y=24..26)
    cv.px(15, 24, "yellow", 3)
    cv.px(16, 24, "yellow", 5)   # T-handle top
    cv.px(17, 24, "yellow", 4)
    cv.hline(15, 18, 25, "yellow", 4)
    cv.px(18, 25, "orange", 4)
    cv.px(18, 26, "yellow", 2)   # downward tap spout
    cv.px(19, 26, "yellow", 0)

    return cv.save("sp-ogv2-barrels.png")


# ==============================================================================
# 6. sp-ogv2-steam-vent.png (16x32, 1x2)
# ==============================================================================
def build_steam_vent(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)

    # --- Opaque bottom-right ground shadow ---
    cv.rect(3, 28, 14, 30, "kuro", 0)
    cv.hline(4, 14, 31, "ink", 0)
    cv.vline(15, 28, 30, "ink", 0)

    # --- Bolted Square 3/4 Iron Base Grate (x=1..13, y=25..30) ---
    cv.rect(1, 25, 12, 28, "steel", 3)
    cv.hline(1, 12, 25, "kuro", 0)
    cv.vline(1, 25, 29, "kuro", 0)
    cv.vline(12, 25, 29, "kuro", 0)
    cv.hline(2, 11, 26, "steel", 4)
    # 4 corner steel/brass bolts
    for bx, by in ((2, 26), (11, 26), (2, 28), (11, 28)):
        cv.px(bx, by, "steel", 6)
    # Street vent grate slots on left and right of pipe collar
    cv.vline(3, 26, 27, "kuro", 0)
    cv.vline(10, 26, 27, "kuro", 0)
    # Copper/brass pipe base collar flange (x=4..9, y=25..27)
    cv.hline(4, 9, 26, "orange", 3)
    cv.px(5, 26, "yellow", 4)
    cv.hline(4, 9, 27, "orange", 2)
    # Heavy vertical base curb (y=29..30)
    cv.hline(2, 11, 29, "kuro", 2)
    cv.px(2, 29, "steel", 3)
    cv.px(3, 29, "steel", 3)
    cv.hline(1, 13, 30, "kuro", 0)

    # --- Riveted Iron & Copper Flue Stack (x=4..9, y=14..25) ---
    for y in range(14, 26):
        cv.px(4, y, "kuro", 0)
        cv.px(5, y, "steel", 4)      # sunlit left iron highlight
        cv.px(6, y, "kuro", 3)       # mid iron
        cv.px(7, y, "kuro", 2)
        cv.px(8, y, "kuro", 1)       # right shadow
        cv.px(9, y, "kuro", 0)
        if y in (15, 18, 23, 25):
            cv.px(6, y, "steel", 5)  # vertical rivet seam

    # Burnished copper collar band at y=20..21
    for y in (20, 21):
        cv.px(4, y, "orange", 0)
        cv.px(5, y, "orange", 5 if y == 20 else 4)
        cv.px(6, y, "orange", 3)
        cv.px(7, y, "orange", 2)
        cv.px(8, y, "orange", 1)
        cv.px(9, y, "orange", 0)
    cv.px(6, 20, "yellow", 5)
    cv.px(8, 20, "yellow", 3)

    # Small brass pressure gauge on front-left of stack (x=3..5, y=16..18)
    cv.rect(3, 16, 5, 18, "yellow", 3)
    cv.px(3, 16, "yellow", 5)
    cv.px(4, 17, "cream", 6)  # bright gauge dial face
    cv.px(3, 18, "yellow", 0)

    # --- Side Brass Tee & Crimson Pressure Valve Handwheel (x=9..14, y=16..22) ---
    cv.hline(9, 11, 19, "yellow", 3)
    cv.hline(9, 11, 20, "yellow", 1)
    # 3/4 Valve wheel (x=11..14, y=16..22)
    cv.hline(12, 13, 16, "red", 4)
    cv.px(11, 17, "red", 5)
    cv.px(14, 17, "red", 2)
    cv.px(11, 18, "red", 4)
    cv.px(13, 18, "steel", 4)
    cv.px(14, 18, "maple", 1)
    cv.px(11, 19, "red", 3)
    cv.px(12, 19, "yellow", 5)  # brass hub nut
    cv.px(14, 19, "maple", 1)
    cv.px(11, 20, "red", 2)
    cv.px(13, 20, "steel", 3)
    cv.px(14, 20, "maple", 0)
    cv.px(11, 21, "maple", 1)
    cv.px(14, 21, "maple", 0)
    cv.hline(12, 13, 22, "maple", 0)

    # --- Flared Copper Flue Crown & Circular 3/4 Top Mouth (x=3..10, y=11..14) ---
    # Neck flare at y=14
    cv.px(4, 14, "orange", 0)
    cv.px(5, 14, "orange", 4)
    cv.px(6, 14, "orange", 3)
    cv.px(7, 14, "orange", 2)
    cv.px(8, 14, "orange", 1)
    cv.px(9, 14, "orange", 0)

    # Wide flared copper crown (x=3..10, y=11..13)
    cv.hline(4, 9, 11, "orange", 4)
    cv.px(3, 11, "orange", 0)
    cv.px(4, 11, "yellow", 5)
    cv.px(10, 11, "orange", 0)

    cv.px(3, 12, "orange", 0)
    cv.px(4, 12, "orange", 5)
    # Dark 3/4 circular flue mouth (x=5..8, y=12)
    cv.hline(5, 8, 12, "kuro", 0)
    cv.px(9, 12, "orange", 2)
    cv.px(10, 12, "orange", 0)

    cv.px(3, 13, "orange", 0)
    cv.px(4, 13, "orange", 5)
    cv.px(5, 13, "yellow", 4)  # front rim highlight + rivet
    cv.px(6, 13, "orange", 4)
    cv.px(7, 13, "orange", 3)
    cv.px(8, 13, "yellow", 3)  # rivet
    cv.px(9, 13, "orange", 1)
    cv.px(10, 13, "orange", 0)

    # --- Layered Stylized Crisp Pixel Steam Puff (y=0..12, x=2..15) ---
    # Helper to stamp layered cloud circles, then shade crisply by light & pocket depth
    steam_mask: dict[tuple[int, int], int] = {}  # 1=lower jet, 2=mid billow, 3=upper crown

    def add_puff(cx: float, cy: float, rx: float, ry: float, layer: int) -> None:
        for y in range(0, 13):
            for x in range(0, 16):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    steam_mask[(x, y)] = max(steam_mask.get((x, y), 0), layer)

    # Pressurized narrow jet shooting out of mouth (x=6..7, y=10..12)
    add_puff(6.5, 10.8, 1.8, 2.0, 1)
    # Mid billowing twin curls (y=5..10)
    add_puff(5.5, 7.8, 2.8, 2.3, 2)
    add_puff(9.2, 7.5, 2.9, 2.4, 2)
    # Upper large sunlit billow drifting right (y=1..6)
    add_puff(8.0, 3.8, 3.6, 2.8, 3)
    add_puff(11.8, 2.5, 2.8, 2.2, 3)
    # Detached crisp little wisp on top-left (x=2..4, y=3..4)
    cv.px(2, 4, "coolwhite", 3)
    cv.px(3, 3, "white", 6)
    cv.px(3, 4, "coolwhite", 4)
    cv.px(4, 3, "coolwhite", 2)

    for (x, y), layer in sorted(steam_mask.items()):
        has_n = (x, y - 1) in steam_mask
        has_s = (x, y + 1) in steam_mask
        has_w = (x - 1, y) in steam_mask
        has_e = (x + 1, y) in steam_mask

        # Outer bottom/right edge -> soft slate-violet steam contour (never black!)
        if not has_s and y <= 10:
            cv.px(x, y, "coolwhite", 0 if x >= 9 else 1)
        elif not has_e and x >= 10:
            cv.px(x, y, "coolwhite", 1)
        # Sunlit top/left crest -> pure luminous white
        elif not has_n or not has_w:
            if y <= 6 and x <= 12:
                cv.px(x, y, "white", 6)
            else:
                cv.px(x, y, "white", 5)
        else:
            # Interior layered billow shading (internal crease between layer 2 and layer 3)
            above_layer = steam_mask.get((x, y - 1), layer)
            below_layer = steam_mask.get((x, y + 1), layer)
            if below_layer < layer:
                cv.px(x, y, "coolwhite", 2)  # billow overlap shadow
            elif above_layer > layer:
                cv.px(x, y, "coolwhite", 3)
            elif x <= 8 and y <= 5:
                cv.px(x, y, "white", 6)
            elif x <= 9 and y <= 8:
                cv.px(x, y, "white", 5)
            else:
                cv.px(x, y, "coolwhite", 4)

    # Crisp pressurized bright jet core right out of the copper mouth (y=11..12)
    cv.px(6, 12, "white", 6)
    cv.px(7, 12, "coolwhite", 4)
    cv.px(6, 11, "white", 6)
    cv.px(7, 11, "white", 5)

    return cv.save("sp-ogv2-steam-vent.png")


def main() -> None:
    ramps = load_ramps()
    outputs = [
        build_stall_fish(ramps),
        build_stall_fruit(ramps),
        build_hydrant(ramps),
        build_drill_press(ramps),
        build_barrels(ramps),
        build_steam_vent(ramps),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Wrote {p.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
