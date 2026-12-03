#!/usr/bin/env python3
"""Carbon Medium 1-Pass generator for Wave 1 JP-City vehicles (5x 64x32) & boulevard trees (3x 48x64).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Gold anchors:
  - harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png (3/4 vehicle grammar)
  - harness/object-gen-v2/references/mc-c-city-tree-keyaki.png (3/4 multi-cluster boulevard tree grammar)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image

RGBA = tuple[int, int, int, int]

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            r = int(h[1:3], 16)
            g = int(h[3:5], 16)
            b = int(h[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
            allowed.add((r, g, b))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[RGBA] = []
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[y][x]
                assert a in (0, 255), f"Invalid alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r,g,b)} at ({x},{y})"
                flat.append((r, g, b, a))
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ============================================================================
# PART 1: 3/4 VEHICLES (64x32 = 4x2 tiles, facing right, body 58-60px wide)
# ============================================================================

def draw_ground_shadow_car(cv: Canvas, x_left: int, x_right: int) -> None:
    k0 = RAMPS["kuro"][0]
    a0 = RAMPS["asphalt"][0]
    a1 = RAMPS["asphalt"][1]
    # Solid binary-alpha shadow shifted +1..2px right-down under chassis & wheels
    cv.hline(x_left + 3, x_right, 26, k0)
    cv.hline(x_left + 2, x_right + 1, 27, k0)
    cv.hline(x_left + 2, x_right + 1, 28, a0)
    cv.hline(x_left + 3, x_right + 1, 29, a0)
    cv.hline(x_left + 5, x_right, 30, a1)
    # Deepest contact pockets under tires
    cv.hline(x_left + 7, x_left + 17, 29, k0)
    cv.hline(x_right - 17, x_right - 7, 29, k0)


def draw_wheel(cv: Canvas, cx: int, cy: int, style: str = "spoke") -> None:
    k0 = RAMPS["kuro"][0]
    k1 = RAMPS["kuro"][1]
    k2 = RAMPS["kuro"][2]
    st1 = RAMPS["steel"][1]
    st3 = RAMPS["steel"][3]
    st4 = RAMPS["steel"][4]
    st5 = RAMPS["steel"][5]
    st6 = RAMPS["steel"][6]

    # Wheel well dark arch recess (9x6 arch above axle)
    for dy in range(-5, 2):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 27:
                cv.set(cx + dx, cy + dy, k0)

    # Tire rubber (radius ~4.2 -> 9x9 crisp pixel circle y=cy-4..cy+4)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 18:
                if d2 >= 11:
                    # Upper-left subtle rubber sheen vs dark tread
                    col = k2 if (dx <= -1 and dy <= -2) else (k0 if dy >= 2 else k1)
                    cv.set(cx + dx, cy + dy, col)
                else:
                    # Inner alloy/steel rim
                    if style == "vip":
                        # Executive chrome dish rim
                        col = st6 if (dx <= 0 and dy <= 0) else st4
                        if dx == 0 and dy == 0:
                            col = st1
                        elif abs(dx) == 2 and abs(dy) == 2:
                            col = st3
                    elif style == "sport":
                        # Gunmetal twin-spoke rim with machined lip
                        if abs(dx) + abs(dy) == 3:
                            col = st5
                        elif dx == 0 and dy == 0:
                            col = RAMPS["red"][3]
                        elif dx == 0 or dy == 0:
                            col = st4
                        else:
                            col = st1
                    elif style == "kei":
                        # Compact silver steel/alloy wheel with 4 lug dots
                        col = st4 if (dx + dy) <= 0 else st3
                        if dx == 0 and dy == 0:
                            col = st1
                        elif abs(dx) == 1 and abs(dy) == 1:
                            col = st5
                    else:
                        # Classic 5-spoke silver alloy
                        if dx == 0 and dy == 0:
                            col = st1
                        elif dx == 0 or dy == 0 or (dx == -1 and dy == -1):
                            col = st6 if (dx <= 0 and dy <= 0) else st4
                        else:
                            col = st3 if d2 >= 6 else st1
                    cv.set(cx + dx, cy + dy, col)


def fill_glass_with_sheen(cv: Canvas, x0: int, x1: int, y0: int, y1: int, sheen_offsets: tuple[int, ...]) -> None:
    g = RAMPS["glass"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Roof overhang shadow at top row of window
            if y == y0:
                col = g[0]
            elif y == y1:
                col = g[2]
            else:
                col = g[1]
            # 45-degree sky sheen streaks
            rel = (x - x0) + (y - y0)
            if rel in sheen_offsets and y > y0:
                col = g[5] if (rel == sheen_offsets[0]) else g[4]
            cv.set(x, y, col)


def generate_sedan(
    variant: str,
    body_cols: dict[str, RGBA],
    x_min: int,
    x_max: int,
) -> Canvas:
    """3/4 right-facing Japanese 3-box sedan (64x32, visible roof ~33% of body height)."""
    cv = Canvas(64, 32)
    c_out = body_cols["out"]
    c_dark = body_cols["dark"]
    c_shade = body_cols["shade"]
    c_low = body_cols["low"]
    c_mid = body_cols["mid"]
    c_top = body_cols["top"]
    c_spec = body_cols["spec"]
    c_roof = body_cols["roof"]

    k0, k1, k2 = RAMPS["kuro"][0], RAMPS["kuro"][1], RAMPS["kuro"][2]
    g = RAMPS["glass"]
    st = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    rd = RAMPS["red"]
    og = RAMPS["orange"]

    draw_ground_shadow_car(cv, x_min, x_max)

    # Roof & cabin horizontal anchors scaled to x_min..x_max
    r_left = x_min + 13
    r_right = x_max - 23

    # Optional shark-fin antenna on metallic silver sedan
    if variant == "silver":
        cv.set(r_left + 3, 3, c_out)
        cv.set(r_left + 4, 3, c_mid)

    # 1) VISIBLE 3/4 ROOF TOP PLANE (y=4..10 -> 7px tall top plane!)
    cv.hline(r_left + 2, r_right, 4, c_out)
    for y in range(5, 10):
        dy = y - 5
        lx = r_left + 1 - (dy // 2)
        rx = r_right + 1 + dy
        # Far & rear outline
        cv.set(lx - 1, y, c_out)
        # Slanted rear glass visible at 3/4 left of roof
        rg_l = lx
        rg_r = lx + 2
        for gx in range(rg_l, rg_r + 1):
            cv.set(gx, y, g[4] if (gx + y) % 5 == 0 else g[1])
        # C-pillar between rear glass and roof/side window
        cp_l = rg_r + 1
        cp_r = cp_l + 1
        cv.hline(cp_l, cp_r, y, c_top if y >= 8 else c_roof)
        # Main sunlit roof top sheet
        rf_l = cp_r + 1
        rf_r = r_right + (dy // 3)
        for rxp in range(rf_l, rf_r + 1):
            if y == 5:
                col = c_mid
            elif y == 7 and (rf_l + 2 <= rxp <= rf_r - 2):
                # Subtle longitudinal roof stamping crease
                col = c_top
            elif y >= 8:
                col = c_spec
            else:
                col = c_roof
            cv.set(rxp, y, col)

        # Executive tinted sunroof on charcoal black sedan
        if variant == "black" and 6 <= y <= 8:
            sr_l, sr_r = rf_r - 8, rf_r - 3
            for sx in range(sr_l, sr_r + 1):
                cv.set(sx, y, g[4] if (sx + y == sr_l + 7) else (g[0] if y == 6 else g[2]))

        # Slanted front windshield visible on right of roof (y=5..9)
        ws_l = rf_r + 1
        ws_r = rx
        for wx in range(ws_l, ws_r + 1):
            d_rel = (wx - ws_l) + dy
            if wx == ws_r:
                col = k0  # Far-side A-pillar frame
            elif d_rel in (2, 3):
                col = g[6] if d_rel == 2 else g[5]  # Crisp diagonal sky reflection
            elif d_rel == 6:
                col = g[4]
            else:
                col = g[2] if y >= 8 else g[1]
            cv.set(wx, y, col)

    # Row y=10: Trunk far edge + rear window base + roof drip rail + near A-pillar + windshield + hood start
    cv.hline(x_min + 3, r_left - 2, 10, c_out)  # Trunk far outline
    cv.hline(r_left - 1, r_left + 1, 10, g[2])  # Rear glass base
    cv.hline(r_left + 2, r_left + 4, 10, c_roof)  # C-pillar
    cv.hline(r_left + 5, r_right + 1, 10, c_spec)  # Bright near roof rail
    cv.set(r_right + 2, 10, c_spec)  # Near A-pillar top
    for wx in range(r_right + 3, r_right + 8):
        cv.set(wx, 10, g[5] if wx in (r_right + 4, r_right + 5) else g[2])
    cv.set(r_right + 8, 10, k0)  # Far A-pillar

    # 2) TRUNK DECK + SIDE WINDOWS + LOWER WINDSHIELD + 3/4 HOOD TOP PLANE (y=11..14)
    b_pillar_x = r_left + 14
    for y in range(11, 15):
        dy = y - 11
        # 3/4 Trunk top plane on left (x_min+1 .. r_left)
        tr_l = x_min + (2 if y == 11 else 1)
        tr_r = r_left - 1 + (dy // 2)
        cv.set(tr_l - 1, y, c_out)
        for tx in range(tr_l, tr_r + 1):
            cv.set(tx, y, c_spec if y == 14 else (c_roof if y <= 12 else c_top))

        # C-pillar sloping into rear deck
        cp_l = tr_r + 1
        cp_r = cp_l + (2 if y <= 12 else 1)
        cv.hline(cp_l, cp_r, y, c_top if y < 14 else c_spec)

        # Rear door window + quarter glass
        rw_l = cp_r + 1
        rw_r = b_pillar_x - 1
        for x in range(rw_l, rw_r + 1):
            rel = (x - rw_l) + dy
            if y == 11:
                col = g[0]
            elif rel in (3, 4):
                col = g[5] if rel == 3 else g[4]
            elif rel == 8:
                col = g[3]
            else:
                col = g[1] if y <= 12 else g[2]
            cv.set(x, y, col)

        # Gloss dark B-pillar
        cv.set(b_pillar_x, y, k0)
        cv.set(b_pillar_x + 1, y, k1)

        # Front door window
        fw_l = b_pillar_x + 2
        ap_near = r_right + 3 + dy  # Slanted near-side A-pillar
        fw_r = ap_near - 1
        for x in range(fw_l, fw_r + 1):
            rel = (x - fw_l) + dy
            if y == 11:
                col = g[0]
            elif rel in (4, 5):
                col = g[6] if rel == 4 else g[4]
            elif rel == 9:
                col = g[3]
            else:
                col = g[1] if y <= 12 else g[2]
            cv.set(x, y, col)

        # Near-side A-pillar in bright body paint
        cv.hline(ap_near, ap_near + 1, y, c_spec if y <= 13 else c_top)

        # Lower slanted front windshield
        ws_l = ap_near + 2
        ws_r = r_right + 8 + (dy // 2)
        for wx in range(ws_l, ws_r + 1):
            if y == 14:
                col = k0  # Dark wiper cowl base
            elif (wx - ws_l) in (1, 2):
                col = g[5] if (wx - ws_l) == 1 else g[4]
            else:
                col = g[2]
            cv.set(wx, y, col)

        # 3/4 HOOD (BONNET) TOP PLANE extending right to nose!
        hd_l = ws_r + 1
        hd_r = x_max - (4 - dy)
        for hx in range(hd_l, hd_r + 1):
            if y == 11:
                col = c_out  # Far edge of hood
            elif hx == hd_r:
                col = c_out
            elif y == 13 and (hd_l + 2 <= hx <= hd_r - 2):
                col = c_mid  # Subtle hood character crease
            elif y == 14:
                col = c_spec  # Near fender top highlight
            else:
                col = c_roof
            cv.set(hx, y, col)

    # Side wing mirror at front window corner (y=14..16)
    mx = r_right + 4
    cv.hline(mx, mx + 2, 14, c_top)
    cv.hline(mx, mx + 2, 15, c_mid)
    cv.set(mx, 16, k0)

    # 3) SCULPTED SIDE BODY, BELTLINE, DOORS, BUMPERS & LIGHTS (y=15..25)
    for y in range(15, 25):
        lx = x_min + (1 if y <= 19 else 0)
        rx = x_max - (1 if y == 15 else 0)
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = c_out
            elif y == 15:
                # Window sill moulding on cabin span, bright fender/trunk ridge elsewhere
                if r_left + 4 <= x <= r_right + 6:
                    col = st[5] if variant in ("silver", "black") else k1
                else:
                    col = c_spec
            elif y == 16:
                col = c_spec  # Crisp continuous shoulder beltline highlight
            elif y in (17, 18):
                col = c_top if y == 17 else c_mid
            elif y in (19, 20):
                col = c_low
            elif y == 21:
                col = c_shade
            elif y == 22:
                # Lower rocker accent crease
                col = c_mid if (x_min + 16 <= x <= x_max - 15) else c_shade
            elif y == 23:
                col = c_dark
            else:  # y == 24
                col = st[4] if (variant == "black" and x_min + 17 <= x <= x_max - 15) else k1
            cv.set(x, y, col)

    # Re-apply side mirror cap over sill at y=15
    cv.hline(mx, mx + 2, 15, c_top)
    cv.set(mx + 2, 15, c_dark)

    # Door vertical panel seams & pull handles
    rear_seam_x = r_left + 4
    front_seam_x = r_right + 6
    for y in range(16, 23):
        cv.set(rear_seam_x + (1 if y >= 20 else 0), y, c_shade if y <= 18 else c_dark)
        cv.set(b_pillar_x + 1, y, c_shade if y <= 18 else c_dark)
        cv.set(front_seam_x, y, c_shade if y <= 18 else c_dark)

    # Door handles (2 doors)
    for hx in (rear_seam_x + 3, b_pillar_x + 4):
        handle_hi = st[5] if variant in ("silver", "black") else c_spec
        cv.hline(hx, hx + 2, 17, handle_hi)
        cv.hline(hx, hx + 2, 18, c_dark)

    # Wrap-around Rear Taillight & Bumper (left side)
    cv.hline(x_min + 1, x_min + 4, 15, rd[3])
    cv.hline(x_min + 1, x_min + 4, 16, rd[4])
    cv.set(x_min + 1, 16, rd[5])
    cv.hline(x_min + 1, x_min + 3, 17, cw[4])  # Reverse clear strip
    cv.set(x_min + 4, 17, rd[2])
    cv.hline(x_min + 1, x_min + 3, 18, og[4])  # Amber turn indicator
    # Rear bumper shelf & exhaust tip
    cv.hline(x_min, x_min + 5, 20, c_top)
    cv.hline(x_min, x_min + 5, 21, c_mid)
    cv.hline(x_min, x_min + 5, 22, c_shade)
    cv.hline(x_min, x_min + 5, 23, k1)
    cv.hline(x_min + 1, x_min + 5, 24, k0)
    cv.hline(x_min + 2, x_min + 3, 24, st[4])  # Chrome exhaust tip

    # Front Wrap-around Headlight, Grille & Bumper (right side)
    cv.hline(x_max - 4, x_max - 2, 15, cw[5])
    cv.hline(x_max - 5, x_max - 2, 16, cw[5])
    cv.set(x_max - 4, 16, g[6])
    cv.hline(x_max - 5, x_max - 3, 17, g[5])
    cv.set(x_max - 5, 17, og[4])  # Front amber corner blinker
    # Grille at nose (x_max-1 .. x_max)
    for gy in range(16, 20):
        cv.set(x_max - 1, gy, st[5] if (gy % 2 == 0 or variant == "silver") else k1)
        cv.set(x_max, gy, k0)
    # Front bumper nose & fog lamp
    cv.hline(x_max - 4, x_max, 20, c_top)
    cv.hline(x_max - 4, x_max, 21, c_mid)
    cv.hline(x_max - 4, x_max, 22, c_shade)
    cv.set(x_max - 2, 22, cw[4])  # Fog light
    cv.set(x_max - 1, 22, k1)
    cv.hline(x_max - 4, x_max, 23, c_dark)
    cv.hline(x_max - 4, x_max - 1, 24, k0)

    # 4) WHEELS & RIMS
    w_style = "vip" if variant == "black" else "spoke"
    draw_wheel(cv, x_min + 12, 24, style=w_style)
    draw_wheel(cv, x_max - 13, 24, style=w_style)
    return cv


def generate_crimson_hatchback() -> Canvas:
    """jp-c-car-red.png — 64x32 crimson 2-box sporty hatchback (distinct long roof + rear spoiler, no trunk box)."""
    cv = Canvas(64, 32)
    rd = RAMPS["red"]
    mp = RAMPS["maple"]
    k0, k1 = RAMPS["kuro"][0], RAMPS["kuro"][1]
    g = RAMPS["glass"]
    st = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    og = RAMPS["orange"]

    c_out = mp[0]
    c_dark = mp[1]
    c_shade = rd[1]
    c_low = rd[2]
    c_mid = rd[3]
    c_top = rd[4]
    c_roof = rd[4]
    c_spec = rd[5]

    x_min, x_max = 3, 60  # 58px car body width
    draw_ground_shadow_car(cv, x_min, x_max)

    # Distinct 2-box hatchback long roof: x=8..37, y=4..10 + rear roof spoiler at x=5..9!
    cv.hline(7, 36, 4, c_out)
    # Sporty rear roof wing/spoiler sticking out at top-left (x=5..9, y=4..6)
    cv.hline(5, 8, 4, c_out)
    cv.hline(5, 9, 5, c_spec)
    cv.hline(5, 8, 6, c_mid)
    cv.set(4, 5, c_out)

    for y in range(5, 11):
        dy = y - 5
        # Steep slanted rear hatchback glass (x=6..10) — drops straight down without a trunk deck!
        hg_l = 6 - (1 if y >= 8 else 0)
        hg_r = 9 - (dy // 3)
        cv.set(hg_l - 1, y, c_out)
        for hx in range(hg_l, hg_r + 1):
            cv.set(hx, y, g[5] if (hx + y == 14) else g[1])
        # Thick sporty hatchback C-pillar
        cp_l = hg_r + 1
        cp_r = cp_l + 2
        cv.hline(cp_l, cp_r, y, c_spec if y >= 9 else c_top)

        # Sunlit crimson hatchback roof panel (y=5..10, 7px visible roof!)
        rf_l = cp_r + 1
        rf_r = 36 + (dy // 3)
        for rxp in range(rf_l, rf_r + 1):
            if y == 5:
                col = c_mid
            elif y == 7 and (rf_l + 2 <= rxp <= rf_r - 2):
                col = c_low  # Sport roof groove
            elif y >= 9:
                col = c_spec
            else:
                col = c_roof
            cv.set(rxp, y, col)

        # Slanted front windshield (right of roof)
        ws_l = rf_r + 1
        ws_r = 38 + dy
        for wx in range(ws_l, ws_r + 1):
            d_rel = (wx - ws_l) + dy
            if wx == ws_r:
                col = k0
            elif d_rel in (2, 3):
                col = g[6] if d_rel == 2 else g[5]
            elif d_rel == 6:
                col = g[4]
            else:
                col = g[2] if y >= 8 else g[1]
            cv.set(wx, y, col)

    # Cabin side windows (upswept rear C-pillar!) + lower windshield + sporty sloped hood (y=11..14)
    b_pillar_x = 26
    for y in range(11, 15):
        dy = y - 11
        # Steep rear hatch tailgate panel & glass lower edge (x=4..12, NO protruding trunk!)
        cv.set(4, y, c_out)
        if y <= 13:
            cv.hline(5, 7, y, g[2])
            cv.set(6, y, g[4] if y == 12 else g[2])
            cv.hline(8, 12 - (dy // 2), y, c_top)
        else:
            cv.hline(4, 11, y, c_spec)

        # Upswept sporty rear door glass
        rw_l = 13 - (dy // 2)
        rw_r = b_pillar_x - 1
        # Kick-up C-pillar trim on lower-left corner of rear window
        if y == 14:
            cv.hline(rw_l, rw_l + 2, y, c_spec)
            rw_l += 3
        elif y == 13:
            cv.set(rw_l, y, c_top)
            rw_l += 1

        for x in range(rw_l, rw_r + 1):
            rel = (x - 12) + dy
            col = g[0] if y == 11 else (g[5] if rel == 3 else (g[4] if rel == 4 else g[1]))
            cv.set(x, y, col)

        # Blackout B-pillar
        cv.set(b_pillar_x, y, k0)
        cv.set(b_pillar_x + 1, y, k1)

        # Front door glass
        ap_near = 39 + dy
        for x in range(b_pillar_x + 2, ap_near):
            rel = (x - (b_pillar_x + 2)) + dy
            col = g[0] if y == 11 else (g[6] if rel == 4 else (g[4] if rel == 5 else g[1]))
            cv.set(x, y, col)

        # Near A-pillar
        cv.hline(ap_near, ap_near + 1, y, c_spec)

        # Lower windshield
        ws_l = ap_near + 2
        ws_r = 44 + (dy // 2)
        for wx in range(ws_l, ws_r + 1):
            cv.set(wx, y, k0 if y == 14 else (g[5] if wx == ws_l + 1 else g[2]))

        # Sporty 3/4 hood top plane (x=ws_r+1 .. 56+dy)
        hd_l = ws_r + 1
        hd_r = 56 + dy
        for hx in range(hd_l, hd_r + 1):
            if y == 11 or hx == hd_r:
                col = c_out
            elif y == 13 and (hd_l + 2 <= hx <= hd_r - 2):
                col = c_low
            elif y == 14:
                col = c_spec
            else:
                col = c_top
            cv.set(hx, y, col)

    # Sporty black-capped wing mirror
    cv.hline(39, 41, 14, k1)
    cv.hline(39, 41, 15, c_top)
    cv.set(39, 16, k0)

    # Sculpted Hatchback Side Body (y=15..24, x=3..60)
    for y in range(15, 25):
        lx = 4 if y <= 17 else 3
        rx = 59 if y == 15 else 60
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = c_out
            elif y == 15:
                col = k1 if (14 <= x <= 42) else c_spec
            elif y == 16:
                col = c_spec
            elif y == 17:
                col = c_top
            elif y in (18, 19):
                col = c_mid
            elif y == 20:
                col = c_low
            elif y == 21:
                col = c_shade
            elif y == 22:
                col = c_mid if (18 <= x <= 44) else c_shade
            elif y == 23:
                col = k1 if (x <= 9 or x >= 55 or 19 <= x <= 43) else c_dark
            else:
                col = k0
            cv.set(x, y, col)

    cv.hline(39, 41, 15, c_top)

    # Door seams & handles
    for y in range(16, 23):
        cv.set(15 + (1 if y >= 20 else 0), y, c_shade if y <= 19 else c_dark)
        cv.set(b_pillar_x + 1, y, c_shade if y <= 19 else c_dark)
        cv.set(42, y, c_shade if y <= 19 else c_dark)
    for hx in (17, b_pillar_x + 4):
        cv.hline(hx, hx + 2, 17, c_spec)
        cv.hline(hx, hx + 2, 18, c_dark)

    # High-mounted LED Hatchback Taillights (y=14..17, x=4..7) & sporty rear diffuser
    cv.hline(4, 7, 14, rd[5])
    cv.hline(4, 7, 15, cw[5])
    cv.hline(4, 6, 16, rd[4])
    cv.set(4, 17, og[4])
    cv.hline(3, 7, 22, k1)
    cv.hline(3, 7, 23, k0)
    cv.set(5, 24, st[4])

    # Sharp swept-back LED Headlights & sporty honeycomb grille (right front)
    cv.hline(55, 58, 15, cw[5])
    cv.hline(54, 58, 16, cw[5])
    cv.set(55, 16, g[6])
    cv.hline(55, 58, 17, g[5])
    cv.set(54, 17, og[4])
    for gy in range(16, 21):
        cv.set(59, gy, k1 if gy % 2 == 0 else k0)
        cv.set(60, gy, k0)
    cv.hline(56, 60, 21, c_mid)
    cv.hline(56, 60, 22, k1)
    cv.set(58, 22, og[4])
    cv.hline(56, 59, 23, k0)

    draw_wheel(cv, 13, 24, style="sport")
    draw_wheel(cv, 48, 24, style="sport")
    return cv


def generate_blue_keivan() -> Canvas:
    """jp-c-car-blue.png — 64x32 sky-blue/navy boxy Japanese kei-van (tall flat ribbed roof + sliding door track)."""
    cv = Canvas(64, 32)
    bl = RAMPS["blue"]
    nv = RAMPS["navy"]
    k0, k1 = RAMPS["kuro"][0], RAMPS["kuro"][1]
    g = RAMPS["glass"]
    st = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    rd = RAMPS["red"]
    og = RAMPS["orange"]

    c_out = nv[0]
    c_dark = nv[1]
    c_shade = nv[2]
    c_low = bl[2]
    c_mid = bl[3]
    c_top = bl[4]
    c_spec = bl[5]

    x_min, x_max = 3, 60  # 58px kei-van body width
    draw_ground_shadow_car(cv, x_min, x_max)

    # 1) BOXY HIGH KEI-VAN ROOF (y=2..9 -> 8px tall visible roof = 34.8% of body height, x=6..46!)
    cv.hline(7, 45, 2, c_out)
    for y in range(3, 10):
        dy = y - 3
        lx = 6 - (1 if y >= 5 else 0)
        rf_r = 45 + (dy // 3)
        cv.set(lx - 1, y, c_out)
        # Vertical rear tailgate edge + rear window glimpse at left (x=lx..lx+1)
        cv.set(lx, y, g[2] if 5 <= y <= 9 else c_mid)
        cv.set(lx + 1, y, c_top if y < 9 else c_spec)
        # Wide flat stamped roof sheet with 3 longitudinal structural ribs!
        for rxp in range(lx + 2, rf_r + 1):
            if y == 3:
                col = c_mid
            elif y in (5, 7) and (lx + 5 <= rxp <= rf_r - 3):
                col = c_mid  # Recessed structural van roof rib
            elif y in (6, 8) and (lx + 5 <= rxp <= rf_r - 3):
                col = c_spec  # Lit ridge of roof rib
            elif y == 9:
                col = c_spec  # Bright rain-gutter rail along side of van roof
            else:
                col = c_top
            cv.set(rxp, y, col)

        # Steep cab-over kei-van windshield on right of roof (x=rf_r+1 .. 46+dy)
        ws_l = rf_r + 1
        ws_r = 46 + dy
        for wx in range(ws_l, ws_r + 1):
            d_rel = (wx - ws_l) + dy
            if wx == ws_r:
                col = k0
            elif d_rel in (2, 3):
                col = g[6] if d_rel == 2 else g[5]
            elif d_rel == 6:
                col = g[4]
            else:
                col = g[2] if y >= 7 else g[1]
            cv.set(wx, y, col)

    # 2) THREE BOXY VAN WINDOWS + STUBBY KEI NOSE (y=10..15)
    for y in range(10, 16):
        dy = y - 10
        cv.set(4, y, c_out)
        # Rear corner D-pillar + vertical pillar taillight start
        if y >= 12:
            cv.set(5, y, rd[4] if y <= 14 else cw[4])
            cv.set(6, y, c_mid)
        else:
            cv.hline(5, 6, y, c_top)

        # Window 1: Rear cargo glass (x=7..17)
        fill_Row = y
        for x in range(7, 18):
            rel = (x - 7) + dy
            col = g[0] if y == 10 else (g[5] if rel == 3 else (g[4] if rel == 4 else g[1]))
            cv.set(x, fill_Row, col)

        # C-pillar / sliding door rear frame (x=18..19)
        cv.set(18, y, c_mid)
        cv.set(19, y, k0)

        # Window 2: Middle sliding-door window (x=20..30)
        for x in range(20, 31):
            rel = (x - 20) + dy
            col = g[0] if y == 10 else (g[5] if rel == 4 else (g[4] if rel == 5 else g[1]))
            cv.set(x, y, col)

        # B-pillar between sliding door and front cab door (x=31..32)
        cv.set(31, y, k0)
        cv.set(32, y, k1)

        # Window 3: Front cab window (x=33 .. 44 + dy//2)
        ap_near = 45 + (dy // 2)
        for x in range(33, ap_near):
            rel = (x - 33) + dy
            col = g[0] if y == 10 else (g[6] if rel == 3 else (g[4] if rel == 4 else g[1]))
            cv.set(x, y, col)

        # Near A-pillar
        cv.hline(ap_near, ap_near + 1, y, c_spec)

        # Lower cab windshield (y=10..13) + stubby kei-van hood (y=12..15)
        if y <= 13:
            ws_l = ap_near + 2
            ws_r = 52 + (dy // 2)
            for wx in range(ws_l, ws_r + 1):
                cv.set(wx, y, k0 if y == 13 else (g[5] if wx == ws_l + 1 else g[2]))
            if y >= 12:
                hd_r = 57 + (y - 12)
                for hx in range(ws_r + 1, hd_r + 1):
                    cv.set(hx, y, c_out if (y == 12 or hx == hd_r) else c_top)
        else:
            # Stubby sloped kei bonnet top plane (x=ap_near+2 .. 59)
            hd_r = 59 if y == 14 else 60
            for hx in range(ap_near + 2, hd_r + 1):
                cv.set(hx, y, c_out if hx == hd_r else (c_spec if y == 15 else c_top))

    # Tall upright van side mirror (x=43..45, y=12..15)
    cv.hline(43, 44, 12, k0)
    cv.hline(43, 44, 13, k1)
    cv.hline(43, 44, 14, k0)
    cv.set(44, 15, k0)

    # 3) VAN LOWER BODY, SLIDING DOOR TRACK & TWO-TONE NAVY SKIRT (y=16..24)
    for y in range(16, 25):
        lx = 4 if y <= 19 else 3
        rx = 60
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = c_out
            elif y == 16:
                col = c_spec  # Crisp horizontal van beltline highlight
            elif y in (17, 18):
                col = c_top if y == 17 else c_mid
            elif y in (19, 20):
                col = c_mid if y == 19 else c_low
            elif y == 21:
                col = c_shade  # Navy two-tone lower trim transition
            elif y in (22, 23):
                col = c_dark
            else:
                col = k0
            cv.set(x, y, col)

    # DISTINCT HORIZONTAL SLIDING-DOOR RAIL TRACK (x=7..19, y=17) + SLIDING DOOR SEAMS!
    cv.hline(7, 19, 17, k0)       # Deep recessed sliding rail channel!
    cv.hline(7, 19, 18, c_low)    # Shadow bevel below rail track
    for y in range(16, 24):
        cv.set(19, y, c_shade if y <= 20 else c_out)  # Rear edge of sliding door
        cv.set(31, y, c_shade if y <= 20 else c_out)  # Front edge of sliding door / B-pillar seam
        cv.set(45, y, c_shade if y <= 20 else c_out)  # Front cab door seam

    # Vertical van door handles (sliding door @ x=29, front door @ x=34)
    for hx in (29, 34):
        cv.vline(hx, 17, 18, k0)
        cv.vline(hx + 1, 17, 18, c_spec)

    # Rear vertical pillar taillight (x=4..5, y=15..19) & flat rear bumper
    cv.hline(4, 5, 15, rd[4])
    cv.hline(4, 5, 16, rd[3])
    cv.hline(4, 5, 17, og[4])
    cv.hline(4, 5, 18, rd[2])
    cv.hline(3, 6, 22, k1)
    cv.hline(3, 6, 23, k0)

    # Upright boxy kei-van Headlights & horizontal van grille (x=56..60)
    cv.hline(56, 59, 16, cw[5])
    cv.hline(56, 59, 17, cw[5])
    cv.set(57, 17, g[6])
    cv.hline(56, 58, 18, g[5])
    cv.set(56, 18, og[4])
    for gy in range(18, 23):
        cv.set(59, gy, st[4] if gy == 19 else k1)
        cv.set(60, gy, k0)
    cv.hline(56, 59, 22, k1)
    cv.set(58, 22, cw[4])
    cv.hline(56, 59, 23, k0)

    draw_wheel(cv, 13, 24, style="kei")
    draw_wheel(cv, 48, 24, style="kei")
    return cv


# ============================================================================
# PART 2: 3/4 BOULEVARD TREES (48x64 = 3x4 tiles, multi-cluster canopy + curb/grate)
# ============================================================================

def draw_tree_pit_and_trunk(
    cv: Canvas,
    species: str,
    fallen_cols: tuple[RGBA, RGBA] | None = None,
) -> None:
    """Centered granite curb + cast-iron tree grate + opaque ground shadow + bark trunk in col 1 row 3 (x=16..31, y=48..63)."""
    k0, k1 = RAMPS["kuro"][0], RAMPS["kuro"][1]
    a0, a1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]
    cc = RAMPS["concrete"]
    st = RAMPS["steel"]
    dw = RAMPS["darkwood"]
    wd = RAMPS["wood"]
    cd = RAMPS["cedar"]
    kn = RAMPS["kinari"]

    # 1) Opaque Ground Shadow (shifted +2px right-down for upper-left sun, scalloped foliage edge)
    for y in range(51, 63):
        for x in range(8, 43):
            dx = (x - 26.0) / 15.5
            dy = (y - 57.0) / 5.2
            # Jagged leaf-cast modulation matching mc-c-city-tree-keyaki shadow grammar
            tooth = 0.08 * (((x * 7 + y * 13) % 5) - 2)
            d = dx * dx + dy * dy + tooth
            if d <= 0.96:
                cv.set(x, y, a0 if d <= 0.68 else a1)

    # 2) 3/4 Granite Curb Frame (x=14..33, y=50..60) around Col 1 (x=16..31)
    # North curb bevel
    cv.hline(15, 32, 50, cc[1])
    cv.hline(14, 33, 51, cc[5])
    cv.set(14, 51, cc[2])
    cv.set(33, 51, cc[2])
    cv.set(20, 51, cc[3])  # Granite block mortar joint
    cv.set(27, 51, cc[3])

    # Side curb stones (y=52..57)
    for y in range(52, 58):
        cv.set(14, y, cc[2] if y == 55 else cc[5])
        cv.set(15, y, cc[4])
        cv.set(32, y, cc[3])
        cv.set(33, y, cc[1])

    # Cast-Iron Slotted Tree Grate strictly spanning middle tile x=16..31, y=52..57!
    for y in range(52, 58):
        for x in range(16, 32):
            if y == 52 or x == 16 or x == 31:
                col = st[1]  # Recessed curb inner shadow / grate rim
            elif x in (23, 24) or y == 55:
                col = st[3]  # Structural cast-iron cross-ribs
            elif (x % 2 == 0) and (y in (53, 54, 56, 57)):
                col = k0     # Drainage grate slots showing dark soil pit below
            else:
                col = st[2]  # Matte cast-iron plate
            cv.set(x, y, col)

    # Center circular iron collar ring around trunk base (x=19..28, y=53..57)
    for x in range(19, 29):
        cv.set(x, 53, st[3])
        cv.set(x, 57, st[1])
    # Dark soil inner ring right around root flare
    cv.hline(19, 28, 55, dw[0])
    cv.hline(19, 28, 56, dw[1])

    # Front 3/4 Granite Curb vertical face (y=58..60, x=14..33)
    for x in range(14, 34):
        # Top front lip (left sunlit, right shaded)
        cv.set(x, 58, cc[5] if x <= 25 else cc[4])
        # Vertical stone face with block joints at x=19, 24, 29
        if x in (14, 33):
            cv.set(x, 59, cc[1])
        elif x in (19, 24, 29):
            cv.set(x, 59, cc[1])
        else:
            cv.set(x, 59, cc[3] if x <= 24 else cc[2])
        # Ground contact dark edge
        cv.set(x, 60, k0)

    # Optional fallen blossom petals / autumn ginkgo leaves on grate & curb!
    if fallen_cols is not None:
        fc_hi, fc_lo = fallen_cols
        for fx, fy, fc in (
            (17, 54, fc_hi),
            (18, 56, fc_lo),
            (29, 53, fc_hi),
            (30, 56, fc_lo),
            (16, 58, fc_hi),
            (27, 58, fc_lo),
        ):
            cv.set(fx, fy, fc)

    # 3) CENTERED TEXTURED DARK BARK TRUNK (x=20..27 shaft, flaring to 19..28 at y=54..56, inside x=16..31!)
    for y in range(36, 57):
        # Slight root flare at y=53..56 and upper fork widen at y=36..39
        lx = 19 if y >= 54 else (19 if y <= 38 else 20)
        rx = 28 if y >= 54 else (28 if y <= 38 else 27)
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = dw[0]  # Material-colored dark bark outline (#140c14)
            elif y <= 41:
                # Deep under-canopy cast shadow across upper trunk
                col = dw[1] if x <= 23 else dw[0]
            else:
                # Left-lit 3D cylindrical bark with vertical grain fissures
                rel_x = x - lx
                if species == "sakura":
                    # Dark purplish-brown cherry bark with horizontal lenticel striations
                    base = wd[3] if rel_x in (1, 2) else (dw[3] if rel_x in (3, 4) else dw[1])
                    if (y % 4 == 1) and rel_x in (2, 3):
                        col = kn[1]  # Pale horizontal cherry lenticel fleck
                    elif (y % 3 == 0) and rel_x == 4:
                        col = dw[2]
                    else:
                        col = base
                elif species == "ginkgo":
                    # Deeply furrowed ochre-brown ginkgo cork bark
                    if rel_x in (1, 2):
                        col = cd[2] if (y + x) % 3 != 0 else dw[3]
                    elif rel_x in (3, 4):
                        col = dw[2] if (y % 2 == 0) else cd[1]
                    else:
                        col = dw[1]
                else:
                    # Zelkova (keyaki) warm plated grey-brown bark
                    if rel_x in (1, 2):
                        col = wd[4] if (y % 5 != 0) else dw[4]
                    elif rel_x == 3:
                        col = dw[4] if (y % 3 != 0) else dw[2]
                    elif rel_x == 4:
                        col = dw[3]
                    else:
                        col = dw[1]
            cv.set(x, y, col)

    # Upper forked limbs reaching into canopy interior (y=26..37) so inner gaps glimpse wood
    for i in range(11):
        y = 36 - i
        # Left ascending limb
        lx_b = 21 - (i * 3) // 4
        cv.hline(lx_b, lx_b + 2, y, dw[1] if i > 4 else dw[2])
        # Right ascending limb
        rx_b = 25 + (i * 3) // 4
        cv.hline(rx_b, rx_b + 2, y, dw[0] if i > 4 else dw[1])


def stamp_tuft(cv: Canvas, cx: int, cy: int, col: RGBA, style: str) -> None:
    """Stamp a crisp 2-4px species-authentic pixel leaf/blossom/fan cluster (never single-pixel noise)."""
    if style == "sakura":
        # Rounded 2x2 / + blossom puff
        cv.set(cx, cy, col)
        cv.set(cx + 1, cy, col)
        cv.set(cx, cy + 1, col)
        if (cx + cy) % 2 == 0:
            cv.set(cx - 1, cy, col)
        else:
            cv.set(cx + 1, cy + 1, col)
    elif style == "ginkgo":
        # Bilobed V/fan-shaped 3x2 autumn ginkgo leaf cluster
        cv.set(cx, cy + 1, col)
        cv.set(cx - 1, cy, col)
        cv.set(cx + 1, cy, col)
        cv.set(cx, cy, col)
    else:
        # Serrated diagonal 3px zelkova leaf blade tuft
        cv.set(cx, cy, col)
        cv.set(cx + 1, cy, col)
        cv.set(cx - 1, cy + 1, col)
        if (cx * 3 + cy) % 2 == 0:
            cv.set(cx, cy - 1, col)


def render_canopy_bough(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[RGBA],
    style: str,
    seed: int,
    tier: int,
) -> None:
    """Sculpt one multi-tufted 3D foliage bough with jagged leafy silhouette & deep overlap crevice."""
    rng = random.Random(seed)
    t0, t1, t2, t3, t4, t5, t6 = tones

    # Generate 9 deterministic angular leaf lobes so NO cluster is ever a smooth ellipse!
    lobes: list[tuple[float, float, float]] = []
    n_lobes = 9
    for i in range(n_lobes):
        ang = (2.0 * math.pi * i) / n_lobes + rng.uniform(-0.18, 0.18)
        amp = rng.uniform(0.14, 0.28)
        lobes.append((ang, amp, rng.uniform(1.5, 2.8)))

    x0 = max(1, int(cx - rx - 4))
    x1 = min(cv.w - 2, int(cx + rx + 4))
    y0 = max(1, int(cy - ry - 4))
    y1 = min(46, int(cy + ry + 4))

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            # Sum scalloped leafy lobes around perimeter
            lobe_boost = 0.0
            for l_ang, l_amp, l_sharp in lobes:
                diff = math.cos(ang - l_ang)
                if diff > 0.35:
                    lobe_boost = max(lobe_boost, l_amp * ((diff - 0.35) / 0.65) ** l_sharp)
            # Pixel-scale serrated leaf-tip tooth
            tooth = 0.07 * (((x * 11 + y * 7 + seed) % 3) - 1)
            dist = math.hypot(dx, dy) - lobe_boost + tooth
            if dist <= 1.0:
                mask.add((x, y))

    # Step 1: Cast a 1-2px deep occlusion crevice shadow onto older boughs underneath (bottom-right)
    for (x, y) in mask:
        for ox, oy in ((1, 1), (0, 1), (1, 2), (0, 2)):
            nx, ny = x + ox, y + oy
            if (nx, ny) not in mask and ny <= 44:
                prev = cv.get(nx, ny)
                if prev[3] == 255:
                    cv.set(nx, ny, t0 if oy == 1 else t1)

    # Step 2: Fill base mass & material-colored jagged silhouette outline
    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Directional light vector from upper-left (-0.65, -0.75)
        lx_n = (x - cx) / rx
        ly_n = (y - cy) / ry
        lit = -(0.62 * lx_n + 0.78 * ly_n)  # +1 at upper-left, -1 at lower-right

        if is_edge:
            # Sun-facing upper-left edge gets softer dark foliage outline; lower-right gets deepest t0
            cv.set(x, y, t1 if lit > 0.15 else t0)
        else:
            if lit < -0.32:
                cv.set(x, y, t1)
            elif lit < 0.05:
                cv.set(x, y, t2)
            elif lit < 0.42:
                cv.set(x, y, t3 if tier >= 1 else t2)
            else:
                cv.set(x, y, t4 if tier >= 1 else t3)

    # Step 3: Stamp discrete 2-4px internal leaf tufts (dark pockets + mid tufts + sunlit upper-left crowns)
    # Internal leaf-pocket dimples so mass never looks flat
    for _ in range(10):
        px = int(cx + rng.uniform(-0.55, 0.55) * rx)
        py = int(cy + rng.uniform(-0.25, 0.65) * ry)
        if (px, py) in mask and (px + 1, py + 1) in mask:
            cv.set(px, py, t1)
            cv.set(px + 1, py, t2)

    # Midtone & sunlit tufts
    n_tufts = 18
    for i in range(n_tufts):
        tx = int(cx + rng.uniform(-0.72, 0.48) * rx)
        ty = int(cy + rng.uniform(-0.75, 0.42) * ry)
        if (tx, ty) not in mask:
            continue
        # Keep a 1px dark rim on lower-right edge intact
        if (tx + 1, ty + 1) not in mask:
            continue
        lx_n = (tx - cx) / rx
        ly_n = (ty - cy) / ry
        lit = -(0.62 * lx_n + 0.78 * ly_n)
        if lit > 0.48 and tier >= 2:
            col = t6 if (tier >= 3 and i % 3 == 0) else t5
        elif lit > 0.15 and tier >= 1:
            col = t5 if (tier >= 2 and i % 2 == 0) else t4
        elif lit > -0.20:
            col = t3
        else:
            col = t2
        stamp_tuft(cv, tx, ty, col, style)

    # Step 4: Re-enforce crisp 1px outer silhouette on the extreme lower-right underside of the bough
    for (x, y) in mask:
        if (x + 1, y) not in mask or (x, y + 1) not in mask:
            lx_n = (x - cx) / rx
            ly_n = (y - cy) / ry
            if (0.55 * lx_n + 0.83 * ly_n) > 0.22:
                cv.set(x, y, t0)


def generate_tree_zelkova() -> Canvas:
    """jp-c-tree-zelkova.png — 48x64 lush green Japanese Keyaki/Zelkova boulevard tree."""
    cv = Canvas(48, 64)
    draw_tree_pit_and_trunk(cv, species="zelkova", fallen_cols=None)

    tones = [
        RAMPS["moss"][0],     # t0: #232a1c deep silhouette & bough valley
        RAMPS["foliage"][1],  # t1: #163428 deep leaf shadow
        RAMPS["foliage"][2],  # t2: #204c2c shaded green foliage
        RAMPS["foliage"][3],  # t3: #2f6a36 rich keyaki green midtone
        RAMPS["green"][3],    # t4: #3c9858 sunlit leaf clusters
        RAMPS["green"][4],    # t5: #68bc74 bright upper-left crown tufts
        RAMPS["foliage"][5],  # t6: #73b83e crisp sunlit apex leaf tips
    ]

    # 9 overlapping ascending/spreading keyaki boughs (back-to-front painter's order)
    boughs = [
        (11.5, 31.5, 9.2, 7.2, 101, 1),   # 1. Back lower-left bough
        (36.0, 31.5, 9.2, 7.2, 102, 0),   # 2. Back lower-right deep shaded bough
        (24.0, 34.0, 8.8, 6.4, 103, 1),   # 3. Lower-center bough arching above trunk
        (36.5, 21.0, 9.2, 7.8, 104, 1),   # 4. Mid-right spreading bough
        (10.5, 20.5, 9.2, 7.8, 105, 2),   # 5. Mid-left lush sunlit bough
        (29.0, 23.5, 8.2, 6.8, 106, 2),   # 6. Center-right inner bough
        (31.5, 13.0, 8.4, 6.8, 107, 2),   # 7. Upper-right crown bough
        (15.5, 12.5, 8.6, 7.0, 108, 3),   # 8. Upper-left sunlit crown bough
        (20.5, 21.5, 8.5, 7.2, 109, 3),   # 9. Front-center-left hero bough
        (24.0,  7.8, 8.2, 5.8, 110, 3),   # 10. Top apex crown
    ]
    for cx, cy, rx, ry, seed, tier in boughs:
        render_canopy_bough(cv, cx, cy, rx, ry, tones, style="zelkova", seed=seed, tier=tier)
    return cv


def generate_tree_sakura() -> Canvas:
    """jp-c-tree-sakura.png — 48x64 Japanese Somei-Yoshino sakura blossom boulevard tree."""
    cv = Canvas(48, 64)
    pk = RAMPS["pink"]
    wh = RAMPS["white"]
    draw_tree_pit_and_trunk(cv, species="sakura", fallen_cols=(pk[5], pk[4]))

    tones = [
        pk[0],   # t0: #3c1c38 deep plum-bark shadow & inner crevices
        pk[1],   # t1: #6a3050 shaded blossom underside
        pk[2],   # t2: #984c6a deep sakura rose
        pk[3],   # t3: #c47088 midtone cherry blossom pink
        pk[4],   # t4: #e09aa8 soft sunlit sakura pink
        pk[5],   # t5: #f4c8cc pale blossom crown puffs
        wh[6],   # t6: #fcfaf4 gleaming sunlit white-pink petal tips
    ]

    # Wide, billowing tiered sakura blossom boughs (with subtle twig peek in lower center)
    boughs = [
        (36.5, 32.0, 9.0, 6.8, 201, 0),   # 1. Lower-right cascading blossom cloud
        (11.0, 31.5, 9.4, 7.0, 202, 1),   # 2. Lower-left cascading blossom cloud
        (24.5, 34.5, 8.0, 5.8, 203, 1),   # 3. Lower-center overhanging cluster
        (37.0, 21.5, 9.2, 7.5, 204, 1),   # 4. Mid-right blossom cloud
        (10.0, 21.0, 9.2, 7.6, 205, 2),   # 5. Mid-left sunlit blossom cloud
        (29.5, 23.0, 8.4, 6.8, 206, 2),   # 6. Center-right blossom puff
        (32.0, 13.5, 8.5, 6.8, 207, 2),   # 7. Upper-right blossom bough
        (15.0, 13.0, 8.8, 7.0, 208, 3),   # 8. Upper-left sunlit blossom bough
        (19.5, 22.0, 8.4, 7.0, 209, 3),   # 9. Front-left hero blossom puff
        (24.0,  8.0, 8.5, 5.8, 210, 3),   # 10. Top sakura dome cluster
    ]
    for cx, cy, rx, ry, seed, tier in boughs:
        render_canopy_bough(cv, cx, cy, rx, ry, tones, style="sakura", seed=seed, tier=tier)

    # Characteristic dark cherry twig glimpse tucked inside a deep bough notch
    dw = RAMPS["darkwood"]
    cv.set(25, 30, dw[0])
    cv.set(26, 29, dw[1])
    cv.set(26, 30, dw[0])
    return cv


def generate_tree_ginkgo() -> Canvas:
    """jp-c-tree-ginkgo.png — 48x64 golden-yellow autumn Japanese Icho/Ginkgo boulevard tree."""
    cv = Canvas(48, 64)
    yl = RAMPS["yellow"]
    og = RAMPS["orange"]
    draw_tree_pit_and_trunk(cv, species="ginkgo", fallen_cols=(yl[4], og[4]))

    tones = [
        yl[0],   # t0: #4a3020 deep bronze-umber outline & bough valleys
        og[1],   # t1: #783420 warm russet deep shadow
        yl[2],   # t2: #aa8024 rich autumn ochre-gold shade
        yl[3],   # t3: #d4ac38 vibrant ginkgo gold midtone
        og[4],   # t4: #e8a448 warm sunlit amber-gold fan leaves
        yl[4],   # t5: #ecd060 bright sunlit yellow ginkgo crown
        yl[5],   # t6: #f8eca0 gleaming pale-gold upper-left fan tips
    ]

    # Distinct upright conical/flame-tiered Japanese boulevard ginkgo silhouette!
    boughs = [
        (34.0, 32.5, 8.6, 6.8, 301, 0),   # 1. Lower-right amber-gold bough
        (13.5, 32.0, 8.8, 6.8, 302, 1),   # 2. Lower-left golden bough
        (24.0, 34.8, 8.2, 5.8, 303, 1),   # 3. Lower-center fan cluster
        (34.5, 22.5, 8.2, 7.2, 304, 1),   # 4. Mid-right tiered fan bough
        (13.0, 22.0, 8.4, 7.2, 305, 2),   # 5. Mid-left sunlit fan bough
        (28.5, 24.0, 7.6, 6.6, 306, 2),   # 6. Center-right golden cluster
        (29.5, 14.5, 7.4, 6.6, 307, 2),   # 7. Upper-right ascending tier
        (17.5, 14.0, 7.6, 6.8, 308, 3),   # 8. Upper-left sunlit ascending tier
        (21.5, 22.5, 7.8, 6.8, 309, 3),   # 9. Front-center hero fan-leaf cluster
        (24.0,  7.2, 6.8, 5.8, 310, 3),   # 10. Tall conical ginkgo spire apex
    ]
    for cx, cy, rx, ry, seed, tier in boughs:
        render_canopy_bough(cv, cx, cy, rx, ry, tones, style="ginkgo", seed=seed, tier=tier)
    return cv


def main() -> None:
    wh = RAMPS["white"]
    cw = RAMPS["coolwhite"]
    st = RAMPS["steel"]
    kr = RAMPS["kuro"]
    ib = RAMPS["ibushi"]

    # 1. jp-c-car-white.png (59px body: x=3..61)
    white_cols = {
        "out": cw[0],     # #5c6480 crisp cool-slate material outline (never black!)
        "dark": wh[0],    # #6e6a84
        "shade": cw[1],   # #8088a0
        "low": cw[2],     # #a4acbe
        "mid": cw[3],     # #c4cad6
        "top": wh[4],     # #e4e0e2
        "roof": wh[5],    # #f2eeea
        "spec": wh[6],    # #fcfaf4
    }
    generate_sedan("white", white_cols, x_min=3, x_max=61).save(OUT_DIR / "jp-c-car-white.png")

    # 2. jp-c-car-silver.png (60px body: x=2..61)
    silver_cols = {
        "out": st[1],     # #30303f dark steel outline
        "dark": st[2],    # #484a58
        "shade": st[3],   # #646874
        "low": st[4],     # #848a92
        "mid": st[5],     # #a8aeb0
        "top": cw[3],     # #c4cad6
        "roof": st[6],    # #cdd2d0
        "spec": cw[5],    # #eef2f2 metallic specular sheen
    }
    generate_sedan("silver", silver_cols, x_min=2, x_max=61).save(OUT_DIR / "jp-c-car-silver.png")

    # 3. jp-c-car-black.png (60px body: x=2..61 — kuro/slate executive ramp, ZERO #000000)
    black_cols = {
        "out": kr[0],     # #14121f deepest kuro (NOT #000000)
        "dark": kr[1],    # #201e30
        "shade": kr[2],   # #2f2e42
        "low": kr[3],     # #414257
        "mid": ib[3],     # #5f5f70 charcoal-slate midtone
        "top": kr[4],     # #575a6c
        "roof": kr[5],    # #727685 top-lit dark slate roof
        "spec": kr[6],    # #949aa2 crisp executive specular edge
    }
    generate_sedan("black", black_cols, x_min=2, x_max=61).save(OUT_DIR / "jp-c-car-black.png")

    # 4. jp-c-car-red.png (58px body: x=3..60 — crimson 2-box hatchback)
    generate_crimson_hatchback().save(OUT_DIR / "jp-c-car-red.png")

    # 5. jp-c-car-blue.png (58px body: x=3..60 — sky-blue/navy boxy kei-van)
    generate_blue_keivan().save(OUT_DIR / "jp-c-car-blue.png")

    # 6. jp-c-tree-sakura.png (48x64 — boulevard cherry blossom tree)
    generate_tree_sakura().save(OUT_DIR / "jp-c-tree-sakura.png")

    # 7. jp-c-tree-zelkova.png (48x64 — boulevard green zelkova tree)
    generate_tree_zelkova().save(OUT_DIR / "jp-c-tree-zelkova.png")

    # 8. jp-c-tree-ginkgo.png (48x64 — boulevard golden-yellow ginkgo tree)
    generate_tree_ginkgo().save(OUT_DIR / "jp-c-tree-ginkgo.png")

    print("Generated 8 1x PNGs in", OUT_DIR)


if __name__ == "__main__":
    main()
