#!/usr/bin/env python3
"""
J06_B02 — Japanese Onsen, Ryokan & Sento Objects (j06_onsen_ryokan_sento)
Batch j06_b02: 센토(銭湯) 대중목욕탕·후지산 벽화·반다이·씻는 곳 10종

1-Pass Carbon Medium pixel-art generator locked 100% to `fable-city.json`.
- Zero palette violations (pv = 0)
- Binary alpha only (av = 0, alpha in {0, 255})
- Zero pure black (#000000 = 0px)
- Zero baked-in people (bandai attendant booth kept cleanly open for NPCs)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb: RGBA = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Pixel-exact RGBA canvas with zero anti-aliasing and strict palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = c

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                dy = (y - cy) / max(0.001, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = c

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Sento Motif Helpers
# ---------------------------------------------------------------------------

def draw_mural_frame_and_dado(
    cv: Canvas,
    dado_top: RGBA,
    dado_hi: RGBA,
    dado_mid: RGBA,
    dado_dark: RGBA,
    frame_dark: RGBA,
    frame_mid: RGBA,
    frame_hi: RGBA,
) -> None:
    """
    Class B physical structure for 64x48 sento tile mural:
    - Slim 2px ceramic upper cornice & vertical border pillars (x=1..62, y=1..37)
    - Protruding 3/4 lower bathhouse tile dado ledge (5px top shelf y=38..42 + front tile skirt y=43..46)
    - Grounding shadow at y=47
    """
    # Outer vertical frame (straight orthoprojection edges)
    cv.rect(1, 1, 62, 37, frame_dark)
    cv.hline(2, 61, 1, frame_hi)
    cv.hline(2, 61, 2, frame_mid)
    cv.vline(2, 2, 37, frame_hi)
    cv.vline(61, 2, 37, frame_mid)
    # Recessed inner bezel shadow around mural painting (x=3..60, y=3..37)
    cv.hline(3, 60, 3, frame_dark)
    cv.vline(3, 3, 37, frame_dark)
    cv.vline(60, 3, 37, frame_dark)

    # 3/4 protruding tiled dado shelf below mural (x=1..62, y=38..46)
    cv.rect(1, 38, 62, 46, frame_dark)
    # 5px flat 3/4 top ledge (y=38..42)
    cv.rect(2, 38, 61, 41, dado_top)
    cv.hline(2, 61, 38, dado_mid)  # wall-mural junction crease
    for tx in range(6, 60, 6):
        cv.vline(tx, 39, 41, dado_mid)
    cv.hline(2, 61, 42, dado_hi)   # crisp 1px front lip highlight
    # 1px overhang shadow + 3px mosaic tile front skirt (y=43..46)
    cv.hline(2, 61, 43, dado_dark)
    for y in range(44, 46):
        for x in range(2, 62):
            tone = dado_top if ((x // 3 + y) % 2 == 0) else dado_mid
            cv.set(x, y, tone)
    cv.hline(2, 61, 46, frame_dark)
    # Grounding floor shadow (right-bottom bias)
    cv.hline(2, 62, 47, R["kuro"][1])


def draw_pine_cluster(cv: Canvas, cx: int, base_y: int, w_rad: int, h: int, pal: list[RGBA], trunk: RGBA) -> None:
    """Japanese coastal black pine (松) silhouette & layered boughs."""
    cv.vline(cx, base_y - 3, base_y, trunk)
    if w_rad >= 4:
        cv.set(cx - 1, base_y, trunk)
    # Tiered horizontal pine needle pads
    tiers = [
        (base_y - h, max(2, w_rad - 2)),
        (base_y - (h * 2) // 3, w_rad),
        (base_y - h // 3, w_rad + 1),
    ]
    for idx, (ty, rw) in enumerate(tiers):
        for dy in range(-1, 2):
            y = ty + dy
            span = rw - abs(dy)
            for dx in range(-span, span + 1):
                x = cx + dx
                if 4 <= x <= 59 and 4 <= y <= 37:
                    if dy == -1 and dx <= 0:
                        cv.set(x, y, pal[2])
                    elif dy == 1 or dx > span - 1:
                        cv.set(x, y, pal[0])
                    else:
                        cv.set(x, y, pal[1])


def draw_kerorin_basin(cv: Canvas, cx: int, cy: int) -> None:
    """Iconic bright-yellow round Kerorin sento washbasin (8x6 px 3/4 oval)."""
    # Ground shadow
    cv.hline(cx - 3, cx + 4, cy + 3, R["tile"][1])
    # Outer bowl body (yellow[1..4])
    cv.hline(cx - 3, cx + 3, cy + 2, R["yellow"][2])
    cv.hline(cx - 4, cx + 4, cy + 1, R["yellow"][3])
    cv.set(cx - 4, cy + 1, R["yellow"][2])
    cv.set(cx + 4, cy + 1, R["yellow"][1])
    # 3/4 elliptical top rim (4px vertical height: cy-2..cy+1)
    cv.hline(cx - 3, cx + 3, cy - 2, R["yellow"][5])
    cv.hline(cx - 4, cx + 4, cy - 1, R["yellow"][4])
    cv.hline(cx - 4, cx + 4, cy, R["yellow"][4])
    cv.hline(cx - 3, cx + 3, cy + 1, R["yellow"][5])
    # Inner basin hollow & tiny red Kerorin logo print at inner floor
    cv.hline(cx - 2, cx + 2, cy - 1, R["yellow"][3])
    cv.hline(cx - 2, cx + 2, cy, R["yellow"][4])
    cv.set(cx - 1, cy, R["red"][3])
    cv.set(cx, cy, R["red"][3])
    cv.set(cx + 1, cy, R["red"][2])


# ---------------------------------------------------------------------------
# 1. jp-j06-sento-fuji-mural (64x48, 4x3, Class B)
# ---------------------------------------------------------------------------

def gen_sento_fuji_mural() -> Path:
    cv = Canvas(64, 48)
    draw_mural_frame_and_dado(
        cv,
        dado_top=R["coolwhite"][4],
        dado_hi=R["white"][6],
        dado_mid=R["tile"][5],
        dado_dark=R["tile"][2],
        frame_dark=R["tile"][1],
        frame_mid=R["tile"][3],
        frame_hi=R["tile"][5],
    )

    # Painting canvas: x=4..59, y=4..37
    # Bright Showa azure sky gradient
    for y in range(4, 27):
        if y < 11:
            sky = R["blue"][4]
        elif y < 18:
            sky = R["blue"][5]
        elif y < 23:
            sky = R["glass"][5]
        else:
            sky = R["glass"][6]
        cv.hline(4, 59, y, sky)

    # Drifting painted white bathhouse clouds (before Fuji so Fuji rises cleanly in front of far clouds)
    clouds = [
        (13, 10, 7, 2),
        (17, 9, 4, 2),
        (51, 12, 6, 2),
        (23, 16, 5, 1),
    ]
    for cx, cy, rx, ry in clouds:
        cv.ellipse_fill(cx, cy + 1, rx, ry, R["coolwhite"][4])
        cv.ellipse_fill(cx, cy, rx, ry, R["white"][6])

    # Majestic Mount Fuji (peak center x=36, crater top y=9..10, sweeping concave slopes to y=28)
    peak_x = 36.0
    for y in range(9, 29):
        dy = y - 9
        # Classic graceful concave curve of Mt. Fuji: narrow crater, flaring lower skirts
        half_w = 3.2 + dy * 0.85 + (dy * dy) * 0.036
        lx = max(4, int(round(peak_x - half_w)))
        rx = min(59, int(round(peak_x + half_w * 0.94)))
        for x in range(lx, rx + 1):
            rel = x - peak_x
            # Jagged snowline around dy=6..9
            jagged = int(2.0 * math.sin(x * 0.85) + 1.2 * math.cos(x * 1.4))
            snow_limit = 7 + (1 if abs(rel) < 4 else 0) + (jagged // 2)
            if dy <= snow_limit:
                # Snow cap with sunlit left slope & cool shadow ridges on right
                if dy == 0:
                    c = R["white"][6]
                elif rel > half_w * 0.32 or (int(rel) % 4 == 0 and dy >= 4):
                    c = R["coolwhite"][4]
                elif rel < -half_w * 0.2:
                    c = R["white"][6]
                else:
                    c = R["white"][5]
            else:
                # Cobalt-blue painted mountain slopes with ridge gullies
                if rel < -half_w * 0.35:
                    c = R["blue"][4]
                elif rel < 0.15 * half_w:
                    c = R["blue"][3]
                else:
                    c = R["blue"][2]
                # Long snow-filled ravines extending slightly down
                if dy <= snow_limit + 2 and (x in (31, 35, 39, 43)):
                    c = R["coolwhite"][3]
                elif dy >= 15 and ((x + y) % 7 == 0) and rel > 0:
                    c = R["navy"][2]
            cv.set(x, y, c)

    # Crisp dark-blue outline accents along Fuji crater & upper silhouette
    for x in range(33, 40):
        cv.set(x, 8, R["blue"][3])
    cv.hline(34, 38, 9, R["white"][6])

    # Distant misty mountain foothills on left horizon (y=24..27)
    for x in range(4, 24):
        hy = 25 - int(1.6 * math.sin(x * 0.35))
        for y in range(hy, 28):
            cv.set(x, y, R["teal"][3] if y == hy else R["blue"][3])

    # Suruga Bay sparkling azure sea (y=27..37)
    for y in range(27, 38):
        if y < 30:
            sea = R["blue"][4]
        elif y < 34:
            sea = R["blue"][3]
        else:
            sea = R["teal"][3]
        cv.hline(4, 59, y, sea)

    # White surf ripples & wavelets across bay
    ripples = [
        (16, 29, 5), (28, 28, 6), (42, 30, 5),
        (21, 32, 7), (35, 33, 8), (47, 35, 5), (25, 36, 6),
    ]
    for wx, wy, wl in ripples:
        cv.hline(wx, wx + wl, wy, R["coolwhite"][5])
        cv.set(wx + wl // 2, wy, R["white"][6])

    # Two tiny white sailboats on Suruga Bay
    for sx, sy in [(24, 29), (44, 31)]:
        cv.vline(sx, sy - 3, sy, R["white"][6])
        cv.vline(sx + 1, sy - 2, sy, R["coolwhite"][4])
        cv.hline(sx - 1, sx + 2, sy + 1, R["wood"][4])

    # Miho-no-Matsubara sandy pine spit & rocky foreground shores (left & right)
    for y in range(30, 38):
        span_l = 10 + (y - 30) * 2
        cv.hline(4, min(26, 4 + span_l), y, R["cream"][4] if y < 33 else R["earth"][3])
        cv.set(min(27, 5 + span_l), y, R["white"][6])  # breaking beach foam
    for y in range(32, 38):
        span_r = 6 + (y - 32) * 2
        cv.hline(max(44, 59 - span_r), 59, y, R["cream"][4] if y < 34 else R["earth"][3])
        cv.set(max(43, 58 - span_r), y, R["white"][6])

    # Iconic coastal Japanese black pines framing left & right shores
    pine_pal = [R["foliage"][1], R["foliage"][3], R["foliage"][5]]
    draw_pine_cluster(cv, 8, 35, 4, 9, pine_pal, R["wood"][2])
    draw_pine_cluster(cv, 15, 36, 3, 7, pine_pal, R["wood"][2])
    draw_pine_cluster(cv, 21, 37, 2, 5, pine_pal, R["wood"][2])
    draw_pine_cluster(cv, 55, 36, 4, 8, pine_pal, R["wood"][2])
    draw_pine_cluster(cv, 49, 37, 2, 5, pine_pal, R["wood"][2])

    # Subtle 8x8 ceramic bathhouse tile grout lines over sky & water (1-step gentle tint, never black)
    grout_map = {
        R["blue"][4]: R["blue"][3],
        R["blue"][5]: R["blue"][4],
        R["glass"][5]: R["glass"][4],
        R["glass"][6]: R["glass"][5],
        R["white"][6]: R["coolwhite"][5],
        R["white"][5]: R["coolwhite"][4],
    }
    for gx in range(11, 59, 8):
        for y in range(4, 38):
            cur = cv.get(gx, y)
            if cur in grout_map:
                cv.set(gx, y, grout_map[cur])
    for gy in range(11, 37, 8):
        for x in range(4, 60):
            cur = cv.get(x, gy)
            if cur in grout_map:
                cv.set(x, gy, grout_map[cur])

    return cv.save("jp-j06-sento-fuji-mural.png")


# ---------------------------------------------------------------------------
# 2. jp-j06-sento-fuji-sunset (64x48, 4x3, Class B)
# ---------------------------------------------------------------------------

def gen_sento_fuji_sunset() -> Path:
    cv = Canvas(64, 48)
    draw_mural_frame_and_dado(
        cv,
        dado_top=R["cream"][5],
        dado_hi=R["cream"][6],
        dado_mid=R["cream"][3],
        dado_dark=R["stone"][2],
        frame_dark=R["brick"][1],
        frame_mid=R["brick"][3],
        frame_hi=R["orange"][4],
    )

    # Painting canvas: x=4..59, y=4..37
    # Dramatic crimson-amber sunset sky gradient
    for y in range(4, 27):
        if y < 9:
            sky = R["red"][3]
        elif y < 14:
            sky = R["orange"][3]
        elif y < 19:
            sky = R["orange"][4]
        elif y < 23:
            sky = R["yellow"][4]
        else:
            sky = R["yellow"][5]
        cv.hline(4, 59, y, sky)

    # Low glowing golden setting sun disc peeking left of Akafuji (cx=15, cy=20, r=4)
    cv.ellipse_fill(15, 20, 5.2, 5.2, R["yellow"][5])
    cv.ellipse_fill(15, 20, 3.6, 3.6, R["cream"][6])

    # Streaked Hokusai-style sunset clouds across upper sky
    cloud_bands = [
        (7, 8, 18, R["orange"][5], R["red"][4]),
        (42, 7, 57, R["orange"][5], R["red"][4]),
        (6, 13, 22, R["yellow"][5], R["orange"][4]),
        (45, 14, 58, R["yellow"][5], R["orange"][4]),
    ]
    for x0, cy, x1, hi, lo in cloud_bands:
        cv.hline(x0, x1, cy, hi)
        cv.hline(x0 + 2, x1 - 1, cy + 1, lo)

    # Dramatic Crimson-Orange Akafuji (赤富士) — peak center x=35, y=8..28
    peak_x = 35.0
    for y in range(8, 29):
        dy = y - 8
        half_w = 3.4 + dy * 0.86 + (dy * dy) * 0.036
        lx = max(4, int(round(peak_x - half_w * 0.96)))
        rx = min(59, int(round(peak_x + half_w)))
        for x in range(lx, rx + 1):
            rel = x - peak_x
            # Lingering rose-gold snow streaks near crater crown (dy <= 5)
            streak = (x in (32, 33, 35, 37, 38)) and dy <= 7
            if dy <= 3 or (dy <= 5 and abs(rel) <= 4 and (x + y) % 2 == 0):
                c = R["cream"][6] if rel <= 0 else R["pink"][5]
            elif streak:
                c = R["orange"][5] if rel <= 0 else R["pink"][4]
            else:
                # Glowing crimson-vermilion left slope (lit by setting sun at x=15) -> deep wine right slope
                if rel < -half_w * 0.35:
                    c = R["orange"][3] if dy < 13 else R["red"][4]
                elif rel < 0.12 * half_w:
                    c = R["red"][3] if dy < 15 else R["red"][2]
                elif rel < 0.55 * half_w:
                    c = R["red"][2] if dy < 14 else R["maple"][2]
                else:
                    c = R["red"][1]
                # Sculpted volcanic gully ribs
                if dy >= 8 and (int(rel * 0.9 + dy * 0.35) % 5 == 0):
                    c = R["orange"][4] if rel < -2 else R["maple"][1]
            cv.set(x, y, c)

    # Golden-amber sea & dramatic rolling waves below (y=27..37)
    for y in range(27, 38):
        if y < 30:
            sea = R["orange"][4]
        elif y < 34:
            sea = R["orange"][3]
        else:
            sea = R["red"][2]
        cv.hline(4, 59, y, sea)

    # Shimmering sun-path reflection column under the setting sun (x=11..19)
    for y in range(27, 37):
        spread = max(1, 5 - (y - 27) // 2)
        if y % 2 == 1:
            cv.hline(15 - spread, 15 + spread, y, R["yellow"][5])
            cv.set(15, y, R["cream"][6])
        else:
            cv.hline(15 - spread + 1, 15 + spread - 1, y, R["orange"][5])

    # Rolling golden-crested waves across foreground (y=31..37)
    wave_crests = [
        (8, 31, 12), (24, 30, 14), (42, 31, 13),
        (14, 34, 15), (33, 34, 16), (20, 36, 22),
    ]
    for wx, wy, wl in wave_crests:
        cv.hline(wx, min(58, wx + wl), wy, R["yellow"][4])
        cv.hline(wx + 2, min(58, wx + wl - 2), wy, R["cream"][5])
        if wy + 1 <= 37:
            cv.hline(wx + 1, min(58, wx + wl - 1), wy + 1, R["red"][1])

    # Silhouetted dark headland rocks & pines against the golden waves
    sil_pal = [R["cha"][0], R["cha"][1], R["foliage"][1]]
    cv.rect(4, 33, 11, 37, R["cha"][0])
    cv.rect(52, 34, 59, 37, R["cha"][0])
    draw_pine_cluster(cv, 7, 34, 3, 7, sil_pal, R["cha"][0])
    draw_pine_cluster(cv, 55, 35, 3, 6, sil_pal, R["cha"][0])

    # Subtle 8x8 ceramic tile glaze lines
    grout_map = {
        R["red"][3]: R["red"][2],
        R["orange"][3]: R["orange"][2],
        R["orange"][4]: R["orange"][3],
        R["yellow"][4]: R["yellow"][3],
        R["yellow"][5]: R["yellow"][4],
    }
    for gx in range(11, 59, 8):
        for y in range(4, 38):
            cur = cv.get(gx, y)
            if cur in grout_map:
                cv.set(gx, y, grout_map[cur])
    for gy in range(11, 37, 8):
        for x in range(4, 60):
            cur = cv.get(x, gy)
            if cur in grout_map:
                cv.set(x, gy, grout_map[cur])

    return cv.save("jp-j06-sento-fuji-sunset.png")


# ---------------------------------------------------------------------------
# 3. jp-j06-sento-wash-row (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_sento_wash_row() -> Path:
    cv = Canvas(64, 32)

    # Straight vertical outer wall structure: x=2..61, y=1..24 (Class A tiled partition row)
    cv.rect(2, 1, 61, 24, R["tile"][1])

    # 1) 5px flat 3/4 horizontal top tiled shelf ledge (y=1..5) + 1px front lip (y=5) + 1px shadow (y=6)
    cv.rect(3, 1, 60, 4, R["coolwhite"][4])
    cv.hline(3, 60, 1, R["tile"][4])
    for tx in range(7, 59, 4):
        cv.vline(tx, 2, 4, R["coolwhite"][3])
    cv.hline(3, 60, 5, R["white"][6])       # 1px crisp front edge highlight
    cv.hline(3, 60, 6, R["tile"][2])        # 1px under-ledge overhang shadow

    # Small bathhouse shampoo & rinse bottles resting atop the 3/4 tiled shelf
    # Left station bottle (green herbal shampoo)
    cv.rect(16, 0, 18, 3, R["green"][3])
    cv.set(17, 0, R["white"][6])
    # Middle station bottles (pink soap box + blue shampoo)
    cv.rect(35, 1, 37, 4, R["blue"][4])
    cv.set(36, 0, R["white"][5])
    cv.rect(38, 2, 40, 4, R["pink"][4])
    # Right station bottle (amber bottle)
    cv.rect(54, 0, 56, 3, R["orange"][3])
    cv.set(55, 0, R["cream"][5])

    # 2) Front vertical ceramic-tiled washing wall (y=7..20)
    for y in range(7, 21):
        for x in range(3, 61):
            base = R["coolwhite"][5] if ((x // 4 + y // 3) % 2 == 0) else R["coolwhite"][4]
            if x % 4 == 0 or y % 3 == 0:
                base = R["coolwhite"][3]
            cv.set(x, y, base)

    # 3) Three station bays at centers x=13, x=32, x=51
    centers = [13, 32, 51]
    for idx, cx in enumerate(centers):
        # Chrome-framed vertical sento mirror (x=cx-5..cx+5, y=7..15)
        cv.box(cx - 5, 7, cx + 5, 15, R["steel"][3], R["glass"][5])
        cv.hline(cx - 4, cx + 4, 7, R["steel"][6])
        cv.vline(cx - 5, 7, 15, R["steel"][5])
        # Diagonal mirror glass reflection streaks
        for d in range(-2, 4):
            cv.set(cx - 2 + d, 12 - d if 8 <= 12 - d <= 14 else 9, R["glass"][6])
            if 8 <= 13 - d <= 14:
                cv.set(cx - 1 + d, 13 - d, R["white"][6])
        cv.hline(cx - 4, cx + 4, 14, R["glass"][4])

        # Shower hose & head mounted just right of mirror (cx+6..cx+7)
        cv.set(cx + 6, 8, R["white"][6])
        cv.set(cx + 7, 8, R["steel"][4])
        cv.vline(cx + 7, 9, 17, R["coolwhite"][2])
        cv.set(cx + 6, 18, R["coolwhite"][2])

        # Dual Showa push-faucets (カラン) below mirror (y=17..19): Red (hot) left + Blue (cold) right
        cv.hline(cx - 4, cx + 4, 17, R["steel"][4])
        # Red hot tap
        cv.rect(cx - 3, 17, cx - 2, 18, R["steel"][5])
        cv.set(cx - 3, 16, R["red"][4])
        cv.set(cx - 2, 16, R["red"][3])
        cv.set(cx - 3, 19, R["steel"][3])
        # Blue cold tap
        cv.rect(cx + 2, 17, cx + 3, 18, R["steel"][5])
        cv.set(cx + 2, 16, R["blue"][4])
        cv.set(cx + 3, 16, R["blue"][3])
        cv.set(cx + 2, 19, R["steel"][3])

    # 4) Built-in lower tiled basin counter step (y=20..24): 3px 3/4 shelf + 2px front curb
    cv.rect(3, 20, 60, 21, R["tile"][6])
    cv.hline(3, 60, 22, R["white"][6])
    cv.hline(3, 60, 23, R["tile"][4])
    cv.hline(2, 61, 24, R["tile"][1])
    cv.hline(3, 62, 25, R["kuro"][1])  # wall base shadow

    # 5) Foreground yellow Kerorin basins + Showa molded bath stools at each of the 3 stations
    for idx, cx in enumerate(centers):
        # Yellow Kerorin basin resting on the lower counter ledge (slightly offset left of center)
        draw_kerorin_basin(cv, cx - 3, 21)

        # Classic Showa mint-aqua plastic bath stool (風呂椅子) on floor in front (cx+1..cx+8, y=24..30)
        sx = cx + 3
        # Opaque floor shadow under stool
        cv.hline(sx - 3, sx + 4, 30, R["kuro"][1])
        # 4px flat 3/4 plastic stool seat top (y=24..27) with center drain slot
        cv.rect(sx - 3, 24, sx + 3, 27, R["teal"][4])
        cv.hline(sx - 2, sx + 2, 24, R["teal"][5])
        cv.hline(sx - 3, sx + 3, 27, R["white"][5])  # crisp front seat edge
        cv.hline(sx - 1, sx + 1, 25, R["teal"][2])   # iconic oval hand/drain slot in center of stool!
        # Molded curved side legs with front arch opening (y=28..30)
        cv.rect(sx - 3, 28, sx - 2, 29, R["teal"][3])
        cv.rect(sx + 2, 28, sx + 3, 29, R["teal"][2])
        cv.hline(sx - 1, sx + 1, 28, R["kuro"][1])   # hollow arch shadow under stool

    return cv.save("jp-j06-sento-wash-row.png")


# ---------------------------------------------------------------------------
# 4. jp-j06-sento-tile-tub (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------

def gen_sento_tile_tub() -> Path:
    cv = Canvas(64, 48)

    # Grounding floor shadow around tub base (x=3..62, y=46)
    cv.hline(3, 62, 46, R["kuro"][1])
    cv.vline(62, 10, 46, R["kuro"][1])

    # Straight vertical rectangular Class A pool outer footprint: x=2..61, y=6..45
    cv.rect(2, 6, 61, 45, R["tile"][0])

    # 1) Granite & pale-blue ceramic top coping rim around pool perimeter:
    # North rim: y=6..10 (5px deep), West rim: x=2..6, East rim: x=57..61, South rim: y=34..38 (5px deep!)
    for y in range(7, 39):
        for x in range(3, 61):
            if y <= 10 or y >= 34 or x <= 6 or x >= 57:
                speck = ((x * 7 + y * 13) % 5 == 0)
                tone = R["coolwhite"][4] if not speck else R["coolwhite"][3]
                if (x % 6 == 0 and (y <= 10 or y >= 34)) or (y % 6 == 0 and (x <= 6 or x >= 57)):
                    tone = R["tile"][5]  # granite slab joint
                cv.set(x, y, tone)

    # Outer & inner rim bevel highlights
    cv.hline(3, 60, 6, R["tile"][3])
    cv.hline(3, 60, 7, R["white"][5])
    cv.hline(3, 60, 38, R["white"][6])    # crisp 1px front coping lip highlight
    cv.hline(7, 56, 11, R["tile"][1])     # inner pool north edge lip

    # 2) Front vertical mosaic-tiled tub exterior wall (y=39..45, 7px tall Class A front face!)
    cv.hline(3, 60, 39, R["tile"][2])     # 1px under-rim shadow
    for y in range(40, 45):
        for x in range(3, 61):
            # Retro pale-blue & cobalt mosaic checkerboard ceramic tiles
            if y == 41 and (x % 4 in (1, 2)):
                c = R["blue"][3]          # decorative cobalt Greek-key / band stripe
            else:
                c = R["tile"][5] if ((x // 2 + y) % 2 == 0) else R["tile"][4]
                if x > 48:
                    c = R["tile"][4] if c == R["tile"][5] else R["tile"][3]
            cv.set(x, y, c)
    cv.hline(2, 61, 45, R["tile"][0])

    # 3) Inner submerged north mosaic wall (y=12..15) visible above/through water edge for 3/4 basin depth!
    for y in range(12, 16):
        for x in range(7, 57):
            if y == 12:
                c = R["coolwhite"][4] if (x % 2 == 0) else R["tile"][5]
            elif y == 13:
                c = R["blue"][4] if (x % 3 == 0) else R["tile"][6]
            else:
                # Waterline refraction band
                c = R["white"][6] if ((x + y) % 4 == 0) else R["glass"][6]
            cv.set(x, y, c)

    # 4) Hot soaking water interior (x=7..56, y=16..33) split into:
    #    - Left main deep bath (x=7..40)
    #    - Submerged tiled divider wall (x=41..42)
    #    - Right bubbling jacuzzi corner (バイブラ湯, x=43..56)
    for y in range(16, 34):
        for x in range(7, 41):
            # Luminous aqua-turquoise sento water showing subtle submerged mosaic grid
            if y < 20:
                c = R["glass"][5]
            elif y < 28:
                c = R["glass"][4] if ((x // 3 + y // 3) % 2 == 0) else R["teal"][4]
            else:
                c = R["teal"][3] if ((x // 3 + y // 3) % 2 == 0) else R["glass"][3]
            cv.set(x, y, c)

    # Submerged ceramic partition bar between main bath and jacuzzi corner (x=41..42, y=12..33)
    for y in range(12, 34):
        cv.set(41, y, R["coolwhite"][5] if y < 15 else R["glass"][6])
        cv.set(42, y, R["tile"][4] if y < 15 else R["teal"][4])

    # Bubbling jacuzzi corner (x=43..56, y=16..33) churning with organic frothy white-aqua air bubbles
    for y in range(16, 34):
        for x in range(43, 57):
            base = R["glass"][5] if y < 23 else R["teal"][4]
            if ((x // 2 + y) % 3 == 0) and (y % 2 == 0):
                base = R["glass"][6]
            cv.set(x, y, base)
    # Frothy round bubbling jet plumes & scattered micro-bubbles (zero diagonal stripes!)
    for jx, jy in [(47, 19), (53, 21), (46, 26), (52, 28), (48, 31)]:
        cv.ellipse_fill(jx, jy, 2.3, 1.6, R["glass"][6])
        cv.hline(jx - 1, jx + 1, jy, R["white"][6])
        cv.set(jx, jy - 1, R["white"][6])
    for bx, by in [(44, 17), (50, 17), (55, 18), (49, 23), (44, 23), (55, 25), (49, 25), (55, 31), (44, 30), (51, 32)]:
        cv.set(bx, by, R["white"][6])
        if bx + 1 <= 56:
            cv.set(bx + 1, by, R["coolwhite"][5])

    # Shimmering horizontal water caustics & submerged steps in main bath (left corner x=8..15, y=27..33)
    cv.rect(8, 28, 15, 33, R["glass"][5])
    cv.hline(8, 15, 28, R["glass"][6])
    cv.rect(8, 31, 13, 33, R["coolwhite"][4])
    for rx, ry, rw in [(18, 19, 6), (27, 22, 7), (15, 25, 5), (29, 29, 6), (21, 31, 5)]:
        cv.hline(rx, rx + rw, ry, R["glass"][6])
        cv.set(rx + rw // 2, ry, R["white"][6])

    # Chrome grab rail & gushing hot-water spout on north granite rim (x=20..28)
    cv.rect(22, 6, 26, 10, R["steel"][4])
    cv.hline(23, 25, 7, R["steel"][6])
    # Foaming water stream pouring from spout into bath
    cv.rect(23, 10, 25, 15, R["white"][6])
    cv.hline(21, 27, 15, R["white"][6])
    cv.hline(22, 26, 16, R["glass"][6])
    # Stainless grab bars flanking steps (x=10..14)
    cv.vline(10, 5, 10, R["steel"][5])
    cv.vline(14, 5, 10, R["steel"][5])
    cv.hline(10, 14, 5, R["steel"][6])

    # 5) Crisp binary-alpha curling white steam wisps rising above hot pool (y=1..25)
    steam_wisps = [
        # Left wisp
        [(16, 21), (15, 20), (15, 19), (16, 18), (17, 17), (17, 16), (16, 15), (15, 14), (15, 13), (16, 12)],
        # Center-tall curling steam wisp rising above north rim
        [(33, 18), (32, 17), (32, 16), (33, 15), (34, 14), (34, 13), (33, 12), (32, 11), (32, 10),
         (33, 9), (34, 8), (34, 7), (33, 6), (32, 5), (32, 4), (33, 3), (34, 2)],
        # Jacuzzi steam wisp
        [(50, 17), (49, 16), (49, 15), (50, 14), (51, 13), (51, 12), (50, 11), (49, 10),
         (49, 9), (50, 8), (51, 7), (50, 6), (49, 5)],
    ]
    for pts in steam_wisps:
        for i, (sx, sy) in enumerate(pts):
            cv.set(sx, sy, R["white"][6])
            if i % 2 == 0:
                cv.set(sx + 1, sy, R["coolwhite"][5])

    return cv.save("jp-j06-sento-tile-tub.png")


# ---------------------------------------------------------------------------
# 5. jp-j06-sento-bandai (48x32, 3x2, Class A — NO BAKED-IN PERSON!)
# ---------------------------------------------------------------------------

def gen_sento_bandai() -> Path:
    cv = Canvas(48, 32)

    # Grounding floor shadow
    cv.hline(3, 45, 30, R["kuro"][1])

    # 1) Back wooden divider wainscot & retro Showa wall clock header (x=10..37, y=1..13)
    cv.rect(10, 2, 37, 13, R["darkwood"][1])
    cv.rect(11, 3, 36, 12, R["cedar"][3])
    for px in range(13, 36, 3):
        cv.vline(px, 3, 12, R["cedar"][2])
    # 2px top wooden cap rail on back screen
    cv.hline(10, 37, 2, R["cedar"][5])
    cv.hline(10, 37, 3, R["cedar"][6])

    # Wooden bath-tariff fuda boards flanking clock (大人 / 小人 wooden plaques)
    for fx in (13, 32):
        cv.rect(fx, 5, fx + 2, 10, R["cream"][5])
        cv.set(fx + 1, 6, R["darkwood"][2])
        cv.set(fx + 1, 8, R["darkwood"][2])
        cv.set(fx + 1, 9, R["red"][3])

    # Iconic retro octagonal Showa wall clock centered at (cx=24, cy=6) — NO person anywhere!
    cv.ellipse_fill(24, 6, 4.4, 4.4, R["darkwood"][2])
    cv.ellipse_fill(24, 6, 3.2, 3.2, R["cream"][6])
    cv.set(24, 4, R["darkwood"][3])   # 12 o'clock tick
    cv.set(26, 6, R["darkwood"][3])   # 3 o'clock tick
    cv.set(24, 8, R["darkwood"][3])   # 6 o'clock tick
    cv.set(22, 6, R["darkwood"][3])   # 9 o'clock tick
    # Clock hands showing ~4:00 post-school sento opening hour
    cv.vline(24, 4, 6, R["kuro"][1])
    cv.set(25, 7, R["kuro"][1])

    # 2) Elevated wooden Bandai booth (x=5..42, y=11..29) — straight vertical Class A box
    cv.rect(5, 11, 42, 29, R["darkwood"][0])

    # Empty elevated attendant seat well inside the U-counter (x=15..32, y=11..16)
    cv.rect(15, 11, 32, 16, R["wood"][2])
    cv.hline(15, 32, 11, R["darkwood"][2])
    # Cleanly empty crimson zabuton seat cushion waiting for map maker's NPC!
    cv.rect(19, 12, 28, 15, R["red"][3])
    cv.rect(20, 12, 27, 14, R["red"][4])
    cv.hline(23, 24, 13, R["cream"][6])  # tiny central cushion tuft stitch

    # 3) Broad U-shaped polished keyaki-wood counter top:
    # Left wing (x=6..15, y=11..18), Right wing (x=32..41, y=11..18), Front desk (x=6..41, y=14..19: 6px deep 3/4 top!)
    cv.rect(6, 11, 15, 18, R["floorwood"][4])
    cv.rect(32, 11, 41, 18, R["floorwood"][4])
    cv.rect(6, 14, 41, 18, R["floorwood"][4])
    # Woodgrain sheen & highlights on 6px counter top
    cv.hline(6, 14, 11, R["floorwood"][5])
    cv.hline(33, 41, 11, R["floorwood"][5])
    cv.hline(7, 40, 15, R["floorwood"][5])
    cv.hline(6, 41, 19, R["cedar"][6])     # crisp 1px front counter lip highlight
    cv.hline(6, 41, 20, R["darkwood"][1])  # 1px under-counter overhang shadow

    # Props neatly arranged on the Bandai counter top:
    # (a) Left counter: Vintage Showa zenibako wooden/steel cash box (x=8..15, y=12..17)
    cv.box(8, 12, 15, 17, R["darkwood"][1], R["wood"][4])
    cv.rect(9, 12, 14, 14, R["steel"][4])  # metal coin-lid top
    cv.hline(9, 14, 12, R["steel"][6])
    cv.set(11, 15, R["yellow"][4])         # brass keyhole latch
    cv.set(12, 15, R["yellow"][5])

    # (b) Center-left desk: Open guest coin tray ( blue felt dish )
    cv.rect(18, 15, 22, 17, R["blue"][2])
    cv.hline(19, 21, 16, R["blue"][4])
    cv.set(20, 16, R["yellow"][5])         # gleaming 100-yen coin

    # (c) Right counter: Neat twin stacks of folded white sento towels & little soap boxes (x=31..40)
    # Towel stack 1
    cv.rect(33, 10, 38, 14, R["coolwhite"][3])
    cv.rect(33, 10, 38, 12, R["white"][6])
    cv.hline(33, 38, 12, R["coolwhite"][4])
    cv.hline(33, 38, 13, R["white"][5])
    cv.set(35, 11, R["red"][3])            # tiny red ♨/ゆ towel stamp
    # Towel stack 2 (slightly lower beside it)
    cv.rect(27, 14, 31, 17, R["white"][6])
    cv.hline(27, 31, 16, R["coolwhite"][4])
    # Tiny pink & yellow soap boxes
    cv.rect(39, 14, 40, 16, R["pink"][4])
    cv.rect(36, 15, 38, 17, R["yellow"][4])

    # 4) Vertical paneled cedar front apron of the elevated Bandai platform (y=21..29)
    cv.rect(6, 21, 41, 28, R["cedar"][3])
    # Three recessed decorative lattice/panel bays across front
    for bx0, bx1 in [(8, 17), (19, 28), (30, 39)]:
        cv.box(bx0, 22, bx1, 27, R["darkwood"][2], R["cedar"][2])
        for vx in range(bx0 + 2, bx1, 2):
            cv.vline(vx, 23, 26, R["cedar"][4])
    cv.hline(5, 42, 29, R["darkwood"][0])

    # Small side wooden mounting step block on left (x=2..5, y=24..29) for climbing into Bandai
    cv.rect(2, 24, 5, 29, R["darkwood"][0])
    cv.rect(3, 24, 5, 26, R["cedar"][5])
    cv.hline(3, 5, 26, R["cedar"][6])
    cv.rect(3, 27, 5, 28, R["cedar"][3])

    return cv.save("jp-j06-sento-bandai.png")


# ---------------------------------------------------------------------------
# Shared Doorway Noren Builder for 6 (Blue) & 7 (Red) (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

YU_CREST_ROWS = [
    "....##...",
    ".#..##...",
    ".#..####.",
    ".###..###",
    ".##.#..##",
    ".##.#..##",
    "..#.####.",
    "....##...",
    "...##....",
]


def build_sento_noren(filename: str, cloth_ramp: list[RGBA], seal_accent: RGBA, is_male: bool) -> Path:
    """
    Class C 3/4 doorway wooden lintel + posts + 3-panel split sento noren curtain with crisp white 'ゆ' crest.
    """
    cv = Canvas(48, 32)

    # Grounding floor shadow under doorway posts & threshold
    cv.hline(3, 45, 30, R["kuro"][1])
    cv.hline(4, 9, 31, R["kuro"][1])
    cv.hline(39, 44, 31, R["kuro"][1])

    # Warm recessed sliding-door threshold & glimpsed golden bathhouse interior behind curtain (x=8..39, y=7..29)
    cv.rect(8, 7, 39, 28, R["wood"][1])
    # Soft warm interior shoji/lamp glow visible in the lower doorway gap below curtain (y=24..28)
    cv.rect(9, 23, 38, 27, R["wood"][2])
    cv.rect(14, 24, 33, 26, R["cedar"][3])
    # Wooden sliding door floor sill / shikii track (y=28..29, 3/4 top surface)
    cv.hline(8, 39, 28, R["cedar"][5])
    cv.hline(8, 39, 29, R["wood"][3])

    # Cedar doorway posts (left x=3..7, right x=40..44, y=5..30)
    for px0 in (3, 40):
        cv.rect(px0, 5, px0 + 4, 30, R["darkwood"][1])
        cv.rect(px0 + 1, 5, px0 + 3, 27, R["cedar"][3])
        cv.vline(px0 + 1, 5, 27, R["cedar"][4])
        # Stone column base plinth (y=28..30)
        cv.rect(px0 + 1, 28, px0 + 3, 29, R["stone"][4])
        cv.hline(px0 + 1, px0 + 3, 28, R["stone"][5])

    # Upper cedar lintel beam (x=1..46, y=1..6): 4px 3/4 top surface (y=1..4) + front face (y=5..6)
    cv.rect(1, 1, 46, 6, R["darkwood"][1])
    cv.rect(2, 2, 45, 4, R["cedar"][5])
    cv.hline(2, 45, 2, R["cedar"][4])
    cv.hline(2, 45, 4, R["cedar"][6])      # crisp 1px front lintel bevel
    cv.hline(2, 45, 5, R["cedar"][3])
    cv.hline(3, 44, 6, R["darkwood"][1])

    # Bamboo noren hanging pole & cloth loops (x=7..40, y=7)
    cv.hline(7, 40, 7, R["straw"][4])
    for lx in range(10, 39, 4):
        cv.set(lx, 7, cloth_ramp[2])

    # 3-panel split fabric noren curtain:
    # Left flap: x=8..17, Center flap: x=19..29 (11px wide for clean 'ゆ' margin!), Right flap: x=31..39, y=8..24
    flaps = [(8, 17), (19, 29), (31, 39)]
    for fx0, fx1 in flaps:
        # Dark cloth outline
        cv.rect(fx0, 8, fx1, 24, cloth_ramp[0])
        for y in range(8, 24):
            for x in range(fx0 + 1, fx1):
                # Subtle vertical cloth drape folds + top shadow under lintel + crisp sunlit center
                if y == 8:
                    c = cloth_ramp[1]
                elif y == 22:
                    c = cloth_ramp[2]      # stitched lower hem band
                elif y == 23:
                    c = cloth_ramp[3]
                else:
                    fold = (x - fx0) % 4
                    if fold == 1:
                        c = cloth_ramp[4]
                    elif fold == 2:
                        c = cloth_ramp[3]
                    else:
                        c = cloth_ramp[2]
                cv.set(x, y, c)
        # Bottom hem crisp highlight stitches
        for sx in range(fx0 + 1, fx1, 2):
            cv.set(sx, 22, R["coolwhite"][4])

    # Bold calligraphic white 'ゆ' on center flap (x=20..28 inside x=19..29, y=10..18)
    cv.bitmap(
        20,
        10,
        YU_CREST_ROWS,
        {"#": R["white"][6]},
    )
    # Soft 1-tone cloth shadow beneath white strokes (100% palette-locked, binary alpha)
    for dy, row in enumerate(YU_CREST_ROWS):
        for dx, ch in enumerate(row):
            if ch == "#":
                sx, sy = 20 + dx, 11 + dy
                if cv.get(sx, sy) != R["white"][6] and 20 <= sx <= 28 and 10 <= sy <= 20:
                    cv.set(sx, sy, cloth_ramp[1])

    # Traditional small bathhouse gender crest tag on right flap (x=33..37, y=10..15)
    # White circular/square crest seal with blue/red gender mark inside
    cv.rect(33, 10, 37, 15, R["white"][6])
    cv.set(33, 10, cloth_ramp[3])
    cv.set(37, 10, cloth_ramp[3])
    cv.set(33, 15, cloth_ramp[3])
    cv.set(37, 15, cloth_ramp[3])
    if is_male:
        # stylized tiny 男 pixel glyph (3x4)
        cv.rect(34, 11, 36, 12, seal_accent)
        cv.set(35, 13, seal_accent)
        cv.hline(34, 36, 14, seal_accent)
    else:
        # stylized tiny 女 pixel glyph (3x4)
        cv.set(35, 11, seal_accent)
        cv.hline(34, 36, 12, seal_accent)
        cv.set(35, 13, seal_accent)
        cv.set(34, 14, seal_accent)
        cv.set(36, 14, seal_accent)

    # Traditional subtle horizontal wave crest motif on left flap bottom corner (x=11..16, y=18..20)
    cv.hline(11, 16, 19, R["white"][5])
    cv.set(12, 18, R["white"][6])
    cv.set(15, 18, R["white"][6])

    return cv.save(filename)


# ---------------------------------------------------------------------------
# 6. jp-j06-sento-noren-blue (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_sento_noren_blue() -> Path:
    blue_cloth = [R["navy"][0], R["navy"][1], R["blue"][2], R["blue"][3], R["blue"][4]]
    return build_sento_noren("jp-j06-sento-noren-blue.png", blue_cloth, R["blue"][2], is_male=True)


# ---------------------------------------------------------------------------
# 7. jp-j06-sento-noren-red (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_sento_noren_red() -> Path:
    red_cloth = [R["red"][0], R["red"][1], R["red"][2], R["red"][3], R["red"][4]]
    return build_sento_noren("jp-j06-sento-noren-red.png", red_cloth, R["red"][2], is_male=False)


# ---------------------------------------------------------------------------
# 8. jp-j06-sento-locker-wood (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------

def gen_sento_locker_wood() -> Path:
    cv = Canvas(48, 48)

    # Grounding floor shadows under locker cabinet & foreground bench
    cv.hline(3, 46, 42, R["kuro"][1])
    cv.hline(6, 43, 46, R["kuro"][1])

    # 1) Tall straight-sided wooden changing-room locker cabinet (x=2..45, y=2..41) — Class A
    cv.rect(2, 2, 45, 41, R["darkwood"][1])

    # 6px flat 3/4 horizontal cedar cabinet top (y=3..8) + 1px front edge (y=8) + 2px eave shadow (y=9..10)
    cv.rect(3, 3, 44, 7, R["cedar"][5])
    cv.hline(3, 44, 3, R["cedar"][4])
    cv.hline(3, 44, 5, R["cedar"][4])      # plank seam line across 3/4 top
    cv.hline(3, 44, 8, R["cedar"][6])      # 1px crisp front highlight edge
    cv.hline(3, 44, 9, R["darkwood"][1])   # 2px eave overhang shadow
    cv.hline(3, 44, 10, R["darkwood"][2])

    # Charming forgotten guest basket / folded towel resting on the flat 3/4 cabinet top (x=31..40, y=1..6)
    cv.rect(32, 2, 39, 6, R["straw"][2])
    cv.rect(33, 2, 38, 5, R["straw"][4])
    cv.rect(34, 1, 37, 4, R["white"][6])   # crisp white towel peeking from top basket
    cv.hline(34, 37, 3, R["blue"][4])

    # 2) Front wooden locker bank face (x=3..44, y=11..40): 4 columns x 3 rows = 12 numbered cedar lockers
    cv.rect(3, 11, 44, 40, R["wood"][2])

    col_xs = [4, 14, 24, 34]   # each door is 9px wide (4..12, 14..22, 24..32, 34..42)
    row_ys = [11, 21, 31]      # each door is 9px tall (11..19, 21..29, 31..39)

    for r_idx, dy0 in enumerate(row_ys):
        for c_idx, dx0 in enumerate(col_xs):
            dx1 = dx0 + 8
            dy1 = dy0 + 8
            # Locker door recessed cedar frame
            cv.box(dx0, dy0, dx1, dy1, R["darkwood"][2], R["cedar"][4])
            cv.hline(dx0 + 1, dx1 - 1, dy0 + 1, R["cedar"][5])
            cv.vline(dx0 + 1, dy0 + 1, dy1 - 1, R["cedar"][5])
            # Recessed inner wood grain panel
            cv.rect(dx0 + 2, dy0 + 3, dx1 - 3, dy1 - 2, R["cedar"][3])

            # Tiny white enamel locker number tag at top-left (2x2 px)
            cv.rect(dx0 + 1, dy0 + 1, dx0 + 2, dy0 + 2, R["cream"][6])
            cv.set(dx0 + 2, dy0 + 2, R["navy"][2])

            # Iconic Showa aluminum & wooden Matsutake-jo (松竹錠) key plate + hanging wooden key tag!
            cv.rect(dx1 - 2, dy0 + 2, dx1 - 1, dy0 + 6, R["steel"][4])
            cv.set(dx1 - 2, dy0 + 2, R["steel"][6])
            # Wooden key tag inserted in most lockers (leave 2 lockers unlocked/empty key slot for realism!)
            if (r_idx, c_idx) not in ((0, 2), (1, 1)):
                cv.rect(dx1 - 2, dy0 + 4, dx1 - 1, dy0 + 7, R["straw"][5])
                cv.set(dx1 - 2, dy0 + 6, R["red"][3])  # red numbered paint dot on wooden matsutake key!
            else:
                cv.set(dx1 - 2, dy0 + 4, R["darkwood"][0])  # empty key slot

    # 3) Foreground changing-room slatted cedar bench (x=6..41, y=35..45)
    #    Follows `view34-guide.png` "OK: seat top 5 + legs" strictly!
    cv.rect(6, 35, 41, 40, R["darkwood"][1])
    # 5px flat 3/4 slatted bench seat top (y=35..39)
    cv.rect(7, 35, 40, 38, R["cedar"][5])
    cv.hline(7, 40, 37, R["cedar"][3])     # center lengthwise slat gap
    cv.hline(7, 40, 39, R["cedar"][6])     # crisp 1px front seat edge
    cv.hline(7, 40, 40, R["darkwood"][1])  # 1px under-seat shadow

    # Sturdy bench legs (left, center, right) down to y=45
    for lx in (9, 23, 37):
        cv.rect(lx, 41, lx + 2, 45, R["darkwood"][1])
        cv.vline(lx + 1, 41, 45, R["cedar"][3])
    # Horizontal stretcher bar under bench legs
    cv.hline(11, 37, 43, R["wood"][2])

    return cv.save("jp-j06-sento-locker-wood.png")


# ---------------------------------------------------------------------------
# 9. jp-j06-sento-baskets-rack (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def draw_rattan_basket(cv: Canvas, x0: int, y0: int, w: int, h: int, has_towel: bool = False) -> None:
    """Woven rattan sento clothes basket (脱衣かご) with 3/4 elliptical rim & cross-weave texture."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Outer basket silhouette
    cv.rect(x0, y0 + 1, x1, y1, R["wood"][1])
    # 3/4 open woven top rim (3px oval/rounded band at y0..y0+2)
    cv.hline(x0 + 1, x1 - 1, y0, R["straw"][5])
    cv.hline(x0, x1, y0 + 1, R["straw"][4])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, R["wood"][2])  # dark hollow interior
    if has_towel:
        cv.hline(x0 + 2, x1 - 2, y0 + 1, R["white"][6])
        cv.set(x0 + 3, y0 + 1, R["blue"][4])
    cv.hline(x0 + 1, x1 - 1, y0 + 2, R["straw"][5])  # front braided rim lip!
    # Cross-woven rattan body below rim (y0+3..y1-1)
    for y in range(y0 + 3, y1):
        for x in range(x0 + 1, x1):
            weave = ((x + y) % 2 == 0)
            if x >= x1 - 2:
                c = R["straw"][2] if weave else R["floorwood"][2]
            else:
                c = R["straw"][4] if weave else R["floorwood"][4]
            cv.set(x, y, c)
    cv.hline(x0 + 1, x1 - 1, y1, R["wood"][1])


def draw_towel_stack(cv: Canvas, x0: int, y0: int, w: int) -> None:
    """Crisp folded stack of 3 white sento bath towels."""
    x1 = x0 + w - 1
    # 3/4 top face of top towel (3px deep)
    cv.rect(x0, y0, x1, y0 + 2, R["white"][6])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, R["blue"][4])  # classic blue sento towel stripe
    # Layered folded towel edges
    cv.hline(x0, x1, y0 + 3, R["coolwhite"][3])
    cv.hline(x0, x1, y0 + 4, R["white"][5])
    cv.hline(x0, x1, y0 + 5, R["coolwhite"][2])
    cv.hline(x0, x1, y0 + 6, R["white"][5])


def gen_sento_baskets_rack() -> Path:
    cv = Canvas(48, 32)

    # Grounding floor shadow
    cv.hline(3, 46, 30, R["kuro"][1])

    # 1) Class A wooden changing-room cubby shelf (x=2..45, y=4..29) — straight vertical sides
    cv.rect(2, 4, 45, 29, R["darkwood"][1])

    # 5px flat 3/4 cedar shelf top (y=4..8) + 1px front edge (y=8) + 1px overhang shadow (y=9)
    cv.rect(3, 4, 44, 7, R["cedar"][5])
    cv.hline(3, 44, 4, R["cedar"][4])
    cv.hline(3, 44, 8, R["cedar"][6])
    cv.hline(3, 44, 9, R["darkwood"][1])

    # Stacked spare rattan baskets & folded white towels sitting atop the flat 3/4 shelf (y=1..7)
    draw_rattan_basket(cv, 6, 1, 11, 6, has_towel=False)
    draw_rattan_basket(cv, 19, 2, 11, 5, has_towel=True)
    # Neat folded towel stack on right end of top shelf
    cv.rect(33, 2, 41, 6, R["coolwhite"][3])
    cv.rect(33, 2, 41, 4, R["white"][6])
    cv.hline(34, 40, 3, R["red"][3])       # tiny crimson crest stripe
    cv.hline(33, 41, 5, R["white"][5])

    # 2) Open 3x2 wooden cubby grid (y=10..27)
    # Cubby interior shadow backing
    cv.rect(4, 10, 43, 27, R["darkwood"][0])
    # Vertical cedar dividers (x=3, x=17, x=30, x=44)
    for vx in (3, 17, 30, 44):
        cv.vline(vx, 10, 28, R["cedar"][4])
    # Middle horizontal shelf divider (y=18..19) & bottom base rail (y=28..29)
    cv.hline(3, 44, 18, R["cedar"][5])
    cv.hline(3, 44, 19, R["darkwood"][2])
    cv.hline(3, 44, 28, R["cedar"][5])
    cv.hline(2, 45, 29, R["darkwood"][1])

    # Cubby slots:
    # Col 1: x=5..15 (w=11), Col 2: x=18..28 (w=11), Col 3: x=31..42 (w=12)
    # Upper row (y=11..17): Rattan basket, Rattan basket w/ towel, Crisp folded white towel pile
    draw_rattan_basket(cv, 5, 11, 11, 7, has_towel=False)
    draw_rattan_basket(cv, 18, 11, 11, 7, has_towel=True)
    draw_towel_stack(cv, 32, 11, 10)

    # Lower row (y=20..27): Rattan basket, Crisp towel pile, Two nested rattan baskets
    draw_rattan_basket(cv, 5, 21, 11, 7, has_towel=True)
    draw_towel_stack(cv, 19, 21, 9)
    draw_rattan_basket(cv, 32, 21, 10, 7, has_towel=False)

    return cv.save("jp-j06-sento-baskets-rack.png")


# ---------------------------------------------------------------------------
# 10. jp-j06-sento-scale-retro (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_sento_scale_retro() -> Path:
    cv = Canvas(32, 32)

    # -----------------------------------------------------------------------
    # LEFT (x=2..15, y=2..30): Tall Showa cream round-dial analog weighing scale
    # -----------------------------------------------------------------------
    # Grounding floor shadow under scale platform
    cv.hline(3, 16, 30, R["kuro"][1])

    # 1) 3/4 rectangular scale standing platform base (x=2..15, y=22..29)
    cv.rect(2, 22, 15, 29, R["steel"][1])
    # Cream enameled metal rim + 5px 3/4 dark-green ribbed rubber foot mat (y=22..26)
    cv.rect(3, 22, 14, 26, R["cream"][5])
    cv.rect(4, 22, 13, 25, R["midori"][2])
    for ry in (23, 25):
        cv.hline(4, 13, ry, R["midori"][3])  # non-slip rubber tread ribs
    cv.hline(3, 14, 26, R["cream"][6])       # 1px crisp front platform lip
    # 2px front beveled cream steel base skirt (y=27..28)
    cv.hline(3, 14, 27, R["cream"][4])
    cv.hline(3, 14, 28, R["cream"][2])

    # 2) Vertical cylindrical cream column neck (x=7..10, y=14..22)
    cv.vline(7, 14, 22, R["stone"][1])
    cv.vline(8, 14, 22, R["cream"][6])
    cv.vline(9, 14, 22, R["cream"][4])
    cv.vline(10, 14, 22, R["stone"][2])

    # 3) Round analog dial head (cx=8.5, cy=8.0, radius ~6) with 3/4 rear casing depth
    # Rear cream housing depth offset (shifted 1px up-right)
    cv.ellipse_fill(9.0, 7.2, 5.8, 5.8, R["cream"][3])
    # Chrome bezel ring
    cv.ellipse_fill(8.5, 8.0, 5.8, 5.8, R["steel"][2])
    cv.ellipse_fill(8.5, 8.0, 5.0, 5.0, R["steel"][5])
    # Top bezel specular highlight
    cv.hline(6, 11, 3, R["steel"][6])
    # Crisp white circular scale face
    cv.ellipse_fill(8.5, 8.0, 4.0, 4.0, R["white"][6])
    # Scale tick marks around perimeter (12, 2, 3, 5, 6, 7, 9, 10 o'clock)
    for tx, ty in [(8, 4), (9, 4), (12, 7), (12, 9), (9, 11), (8, 11), (5, 9), (5, 7), (6, 5), (11, 5)]:
        cv.set(tx, ty, R["steel"][3])
    # Bold crimson weight pointer needle & center hub
    cv.set(8, 8, R["steel"][2])
    cv.set(9, 7, R["red"][3])
    cv.set(10, 6, R["red"][4])
    cv.set(9, 8, R["red"][3])

    # -----------------------------------------------------------------------
    # RIGHT (x=17..30, y=8..30): Retro Showa mint-blue electric standing fan
    # -----------------------------------------------------------------------
    # Grounding floor shadow under fan base
    cv.hline(19, 30, 30, R["kuro"][1])

    # 1) 3/4 rounded-rectangular vintage mint-blue fan switch base (x=18..29, y=24..29)
    cv.rect(18, 24, 29, 29, R["teal"][0])
    cv.rect(19, 24, 28, 27, R["teal"][4])
    cv.hline(19, 28, 24, R["teal"][5])
    cv.hline(19, 28, 27, R["glass"][6])     # crisp front bevel highlight
    cv.hline(19, 28, 28, R["teal"][2])      # front vertical skirt
    # Iconic retro colorful piano speed push-buttons on the 3/4 top base (stop=red, 1=white, 2=blue, 3=yellow)
    cv.set(21, 26, R["red"][4])
    cv.set(23, 26, R["white"][6])
    cv.set(25, 26, R["blue"][4])
    cv.set(27, 26, R["yellow"][5])

    # 2) Slim cylindrical mint-blue neck post (x=22..25, y=19..24)
    cv.vline(22, 19, 24, R["teal"][1])
    cv.vline(23, 19, 24, R["teal"][5])
    cv.vline(24, 19, 24, R["teal"][3])
    cv.vline(25, 19, 24, R["teal"][0])

    # 3) Circular wire-guard cage & 3 translucent mint-aqua fan blades (cx=23.5, cy=14.0, r=6.2)
    # Rear motor dome visible upper-right behind blades for 3/4 physical depth
    cv.ellipse_fill(25.0, 13.0, 3.5, 3.2, R["teal"][2])
    # Dark cage interior / open wire mesh contrast backing
    cv.ellipse_fill(23.5, 14.0, 6.0, 6.0, R["steel"][2])
    cv.ellipse_fill(23.5, 14.0, 5.1, 5.1, R["kuro"][2])

    # Three distinct retro mint-aqua plastic clover blades (up-left, up-right, bottom)
    # Blade 1 (upper-left)
    cv.ellipse_fill(21.0, 12.0, 2.2, 1.8, R["teal"][4])
    cv.set(20, 11, R["glass"][6])
    # Blade 2 (upper-right)
    cv.ellipse_fill(26.0, 12.2, 2.2, 1.8, R["teal"][3])
    cv.set(26, 11, R["teal"][5])
    # Blade 3 (lower-center)
    cv.ellipse_fill(23.5, 16.6, 2.0, 2.1, R["teal"][4])
    cv.set(23, 17, R["glass"][5])

    # Radial fine chrome wire-guard spokes & outer chrome ring
    for angle_deg in range(0, 360, 15):
        rad = math.radians(angle_deg)
        rx = int(round(23.5 + 5.6 * math.cos(rad)))
        ry = int(round(14.0 + 5.6 * math.sin(rad)))
        tone = R["steel"][6] if (ry <= 13 and rx <= 24) else R["steel"][4]
        cv.set(rx, ry, tone)
    # Crosshair chrome wire guard bars over blades
    for d in (-4, -3, 3, 4):
        cv.set(23 + d, 14, R["steel"][5])
        cv.set(24, 14 + d, R["steel"][5])

    # Central chrome & cobalt-badge spinner hub (x=22..25, y=13..15)
    cv.rect(22, 13, 25, 15, R["steel"][6])
    cv.rect(23, 13, 24, 14, R["blue"][4])
    cv.set(23, 13, R["white"][6])

    return cv.save("jp-j06-sento-scale-retro.png")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------

ITEMS_META = [
    ("jp-j06-sento-fuji-mural", "4x3 (64x48) B | Blue Mt. Fuji tile mural"),
    ("jp-j06-sento-fuji-sunset", "4x3 (64x48) B | Sunset Akafuji tile mural"),
    ("jp-j06-sento-wash-row", "4x2 (64x32) A | 3-mirror wash row + Kerorin"),
    ("jp-j06-sento-tile-tub", "4x3 (64x48) A | Mosaic soaking pool + jacuzzi"),
    ("jp-j06-sento-bandai", "3x2 (48x32) A | Bandai counter (no person)"),
    ("jp-j06-sento-noren-blue", "3x2 (48x32) C | Cobalt 'yu' split noren"),
    ("jp-j06-sento-noren-red", "3x2 (48x32) C | Crimson 'yu' split noren"),
    ("jp-j06-sento-locker-wood", "3x3 (48x48) A | Matsutake-key locker + bench"),
    ("jp-j06-sento-baskets-rack", "3x2 (48x32) A | Rattan clothes baskets shelf"),
    ("jp-j06-sento-scale-retro", "2x2 (32x32) C | Vintage dial scale + fan"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 2
    rows = 5
    cell_w, cell_h = 456, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J06_B02 - Showa Sento Public Bathhouse 10-Pack | 4x Nearest-Neighbor QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 245, 255),
    )

    by_stem = {p.stem: p for p in paths}
    for idx, (stem, sub) in enumerate(ITEMS_META):
        p = by_stem[stem]
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = hdr_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 40, 52, 255),
            outline=(72, 80, 98, 255),
        )
        draw.text((x0 + 14, y0 + 12), f"{idx + 1}. {stem}", fill=(246, 224, 136, 255))
        draw.text((x0 + 14, y0 + 27), sub, fill=(172, 182, 202, 255))

        # 1x actual-size thumbnail box in top-right corner of cell
        thumb_pad = 6
        tx1 = x0 + cell_w - 14
        tx0 = tx1 - (w + thumb_pad * 2)
        ty0 = y0 + 12
        ty1 = ty0 + (h + thumb_pad * 2)
        draw.rectangle([tx0, ty0, tx1, ty1], fill=(26, 29, 38, 255), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0, ty1 + 2), "1x", fill=(140, 150, 170, 255))

        # 4x checkerboard stage centered in lower cell area
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 54 + ((cell_h - 66) - im4.height) // 2
        chk = 8
        for cy in range(0, im4.height, chk):
            for cx in range(0, im4.width, chk):
                tone = (48, 53, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 44, 58, 255)
                draw.rectangle(
                    [
                        sx + cx,
                        sy + cy,
                        min(sx + im4.width - 1, sx + cx + chk - 1),
                        min(sy + im4.height - 1, sy + cy + chk - 1),
                    ],
                    fill=tone,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(92, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_sento_fuji_mural,
        gen_sento_fuji_sunset,
        gen_sento_wash_row,
        gen_sento_tile_tub,
        gen_sento_bandai,
        gen_sento_noren_blue,
        gen_sento_noren_red,
        gen_sento_locker_wood,
        gen_sento_baskets_rack,
        gen_sento_scale_retro,
    ]
    paths = [fn() for fn in builders]
    sheet = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x QA sheet -> {sheet}")


if __name__ == "__main__":
    main()
