#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 12 (b12_rg-tetrapod).

Generates 6 Gold-standard 3/4 top-down RPG assets for `jp-city`:
  1. jp-ogv2-rg-tetrapod.png       (64x32,  4x2) - Seaside concrete wave-breaker tetrapods cluster
  2. jp-ogv2-sf-apartment-5-L.png  (80x48,  5x3) - 5-tile tiled-concrete apartment ground facade (door L)
  3. jp-ogv2-sf-apartment-5-R.png  (80x48,  5x3) - 5-tile tiled-concrete apartment ground facade (door R)
  4. jp-ogv2-sf-apartment-6-L.png  (96x48,  6x3) - 6-tile brick-tile apartment ground facade (door L)
  5. jp-ogv2-sf-apartment-6-R.png  (96x48,  6x3) - 6-tile brick-tile apartment ground facade (door R)
  6. jp-ogv2-sf-apartment-7-L.png  (112x48, 7x3) - 7-tile stone-clad manshon ground facade (door L)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
material-tinted outlines (zero #000000 pixels), top-left lighting, bottom-right grounded
shadows, and 100% preserved door/portal column alignment from `before_strip_4x.png`.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

Color = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR: Color = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, col: Color | None = None) -> None:
        """Paint opaque grounded shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col if col is not None else R["ink"][0]

    def outline_transparent(self, col: Color) -> None:
        """Give filled pixels bordering transparency a crisp material-tinted outline if needed."""
        pass

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-rg-tetrapod.png (64x32, 4x2)
#    Iconic Japanese seaside concrete wave-breaker tetrapods cluster
# =============================================================================
def draw_single_tetrapod(
    c: Canvas,
    cx: int,
    cy: int,
    *,
    scale: str = "front",
    variant: int = 0,
    moss_dy: int = 0,
) -> None:
    """Render one sculptural 4-legged 3/4 precast concrete tetrapod via 3D tapered cones.

    Uses true 3D truncated-cone union + gusset hub blend projected in 3/4 RPG view:
      - Upper leg: tapers smoothly from hub (r=4.2) up to flat circular top crown (r=2.5)
      - Front-left leg: flares forward-left-downward with flat foreshortened circular end-cap
      - Front-right leg: flares forward-right-downward with shaded circular end-cap
      - Rear 4th leg: flares backward-left or backward-right behind the saddle
      - Top-left directional lighting + formwork mold seam + sea-moss tide line
    """
    import math

    con = R["concrete"]
    pav = R["pavement"]
    stn = R["stone"]
    wht = R["white"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]
    ink = R["ink"]
    crm = R["cream"]

    is_front = scale == "front"
    s = 1.0 if is_front else 0.88

    # 4 tetrahedral leg tips relative to central hub (cx, cy) in 3/4 screen space (dx, dy)
    # with (r_hub, r_tip, z_bias)
    tilt = -0.6 if (variant == 1) else (0.5 if variant == 2 else 0.0)
    rear_side = -1 if (variant % 2 == 0) else 1
    legs = [
        # (name, dx_tip, dy_tip, r_hub, r_tip)
        ("rear", rear_side * 6.2 * s, -3.2 * s, 3.2 * s, 2.1 * s),
        ("left", (-9.4 + tilt * 0.4) * s, 5.4 * s, 4.1 * s, 2.6 * s),
        ("right", (9.4 + tilt * 0.4) * s, 5.4 * s, 4.1 * s, 2.6 * s),
        ("top", tilt * s, (-10.2 - (0.6 if variant == 2 else 0.0)) * s, 4.2 * s, 2.5 * s),
    ]

    # Collect pixel coverage & surface normals across bounding box
    mask: dict[tuple[int, int], tuple[str, float, float, float, float]] = {}
    for lname, tx, ty, r0, r1 in legs:
        steps = 28
        for i in range(steps + 1):
            t = i / steps
            # Gusset flare near hub (t < 0.35) so legs fuse organically like cast concrete
            flare = 0.85 * ((1.0 - min(t / 0.42, 1.0)) ** 2) * s
            ax = cx + tx * t
            ay = cy + ty * t
            rad = r0 * (1.0 - t) + r1 * t + flare
            y_scale = 0.82 if lname == "top" else 0.92
            ix0 = int(math.floor(ax - rad - 1))
            ix1 = int(math.ceil(ax + rad + 1))
            iy0 = int(math.floor(ay - rad - 1))
            iy1 = int(math.ceil(ay + rad + 1))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    ddx = (px - ax) / rad
                    ddy = (py - ay) / (rad * y_scale)
                    d2 = ddx * ddx + ddy * ddy
                    if d2 <= 1.0:
                        nz = math.sqrt(max(0.05, 1.0 - d2))
                        nx = ddx * 0.85
                        ny = ddy * 0.85
                        # Flat truncated circular end-caps at tip of each leg (t > 0.86)!
                        is_cap = (t > 0.86)
                        if is_cap:
                            if lname == "top" and py <= ay + 0.9:
                                nx, ny, nz = -0.18, -0.78, 0.60  # upward-facing flat crown!
                            elif lname == "left" and (px - ax) * (-0.8) + (py - ay) * 0.5 > -0.6:
                                nx, ny, nz = -0.58, 0.22, 0.78   # forward-left flat cap
                            elif lname == "right" and (px - ax) * 0.8 + (py - ay) * 0.5 > -0.6:
                                nx, ny, nz = 0.58, 0.28, 0.76    # forward-right flat cap
                        # Depth priority: top & front-left/right override rear
                        prio = (
                            0.0 if lname == "rear"
                            else (1.0 + t * 0.3 if lname in ("left", "right") else 1.25 + (1.0 - t) * 0.2)
                        ) + nz * 0.15
                        prev = mask.get((px, py))
                        if prev is None or prio >= prev[4]:
                            mask[(px, py)] = (lname, nx, ny, t, prio)

    # Light direction: strictly top-left-front (-0.60, -0.62, +0.50)
    lx_v, ly_v, lz_v = -0.60, -0.62, 0.50

    hi = con[6] if is_front else con[5]
    lit = con[5] if is_front else con[4]
    mid_c = con[4] if is_front else con[3]
    shd = con[3] if is_front else pav[3]
    deep = con[2] if is_front else pav[2]
    core = con[1] if is_front else pav[1]
    out_l = con[0]
    out_d = pav[0] if is_front else ink[1]

    # Render interior shaded concrete + crisp material-tinted silhouette outline
    for (px, py), (lname, nx, ny, t, _) in mask.items():
        # Check if silhouette boundary of this tetrapod
        n_missing = sum(1 for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)] if (px + ox, py + oy) not in mask)
        if n_missing > 0:
            # Material-tinted outline: dark concrete on lit top-left, deep pavement on bottom-right
            is_br = ((px + 1, py) not in mask and px > cx) or ((px, py + 1) not in mask and py > cy + 1)
            c.set(px, py, out_d if is_br else out_l)
            continue

        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        ndotl = nx * lx_v + ny * ly_v + nz * lz_v
        if lname == "rear":
            ndotl -= 0.24  # rear leg tucked in ambient shadow
        # Subtle self-shadow in central crotch under upper leg
        if py > cy + 2 and abs(px - cx) <= 2:
            ndotl -= 0.22

        if ndotl > 0.62:
            col = wht[5] if (is_front and lname == "top" and t > 0.72) else hi
        elif ndotl > 0.38:
            col = lit
        elif ndotl > 0.14:
            col = mid_c
        elif ndotl > -0.08:
            col = shd
        elif ndotl > -0.28:
            col = deep
        else:
            col = core
        c.set(px, py, col)

    # Crisp sculptural accents: flat top crown lifting-eye dimple, cap rim bevels & mold seam
    top_cx = int(round(cx + tilt * s))
    top_cy = int(round(cy + (-10.2 - (0.6 if variant == 2 else 0.0)) * s))
    c.set(top_cx, top_cy, shd)  # sunken iron lifting-hook pocket on flat top face
    c.set(top_cx - 1, top_cy, wht[5] if is_front else hi)
    c.set(top_cx, top_cy + 1, hi)

    # Subtle vertical precast mold seam & tie-rod dimple on upper cone
    for sy in range(top_cy + 2, cy + 1):
        cur = c.get(top_cx + 1, sy)
        if cur in (lit, mid_c):
            c.set(top_cx + 1, sy, shd)
    if is_front:
        c.set(cx - 2, cy - 4, core)  # formwork tie-rod hole

    # Foreshortened end-cap rim highlight on left leg & recessed end-cap face on right leg
    cap_lx, cap_ly = int(round(cx - 8.2 * s)), int(round(cy + 4.8 * s))
    cap_rx, cap_ry = int(round(cx + 8.2 * s)), int(round(cy + 4.8 * s))
    if (cap_lx, cap_ly) in mask:
        c.set(cap_lx, cap_ly - 1, hi)
        c.set(cap_lx, cap_ly, mid_c)
        c.set(cap_lx + 1, cap_ly, shd)
    if (cap_rx, cap_ry) in mask:
        c.set(cap_rx, cap_ry - 1, shd)
        c.set(cap_rx, cap_ry, deep)
        c.set(cap_rx - 1, cap_ry + 1, core)

    # --- Coastal Sea-Moss Tide Line & Barnacle Accents on Lower Legs ---
    tide_y = cy + int(round(3.0 * s)) + moss_dy
    for (px, py) in mask:
        cur = c.get(px, py)
        if cur in (out_l, out_d, ink[0]):
            continue
        if py >= tide_y + 1:
            h = (px * 7 + py * 13 + variant * 5) % 9
            if h in (0, 1):
                c.set(px, py, mos[3] if px < cx else mos[2])
            elif h in (2, 3):
                c.set(px, py, mid[2] if px < cx else mos[1])
            elif h == 4 and py >= tide_y + 2:
                c.set(px, py, fol[2] if px < cx else mid[1])
        elif py == tide_y and (px + variant) % 4 == 0 and is_front:
            c.set(px, py, crm[4] if px < cx else stn[4])  # tiny pale barnacles at tide mark


def gen_tetrapod() -> Path:
    c = Canvas(64, 32)
    ink = R["ink"]
    gls = R["glass"]
    til = R["tile"]
    cw = R["coolwhite"]
    pav = R["pavement"]
    con = R["concrete"]
    mos = R["moss"]

    # --- 1) Grounded Coastal Water/Rock-Pool & Bottom-Right Cast Shadow Base (y=19..31) ---
    # Elliptical interlocking shadow + wet dark tidal pool beneath the 5-pod cluster
    ellipses = [
        (14, 21, 11, 4),
        (31, 21, 11, 4),
        (49, 20, 11, 4),
        (23, 27, 13, 4),
        (42, 27, 13, 4),
    ]
    for ex, ey, rx, ry in ellipses:
        for y in range(ey - ry, ey + ry + 1):
            for x in range(ex - rx, ex + rx + 1):
                dx = (x - ex) / rx
                dy = (y - ey) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Bottom-right biased opaque grounded shadow + deep tidewater rim
                    if x >= ex + 2 or y >= ey + 2:
                        col = ink[0] if d2 < 0.72 else ink[1]
                    elif d2 < 0.65:
                        col = gls[0]
                    else:
                        col = gls[1] if (x + y) % 2 == 0 else til[0]
                    c.set(x, y, col)

    # Extra wedged low concrete rubble/toe-stones between pod bases so cluster feels solid
    for wx, wy in [(8, 20), (55, 19), (32, 25)]:
        for dy in range(-2, 2):
            for dx in range(-3, 4):
                if abs(dx) + abs(dy) <= 3:
                    col = pav[0] if (dy == 1 or dx == 3) else (pav[3] if dy < 0 else pav[2])
                    c.set(wx + dx, wy + dy, col)
        c.set(wx - 1, wy, mos[2])
        c.set(wx, wy, mos[1])

    # --- 2) Back Row: 3 Interlocking Weathered Concrete Tetrapods ---
    draw_single_tetrapod(c, 14, 13, scale="back", variant=0, moss_dy=0)
    draw_single_tetrapod(c, 31, 14, scale="back", variant=1, moss_dy=0)
    draw_single_tetrapod(c, 48, 12, scale="back", variant=2, moss_dy=0)

    # Cast deep ambient occlusion shadow from front pods onto back pods' lower saddles
    for ox, oy in [(22, 16), (23, 16), (39, 16), (40, 16), (31, 19), (32, 19)]:
        if c.get(ox, oy)[3] == 255:
            c.set(ox, oy, pav[0])

    # --- 3) Front Row: 2 Prominent Foreground Interlocking Tetrapods ---
    draw_single_tetrapod(c, 22, 21, scale="front", variant=0, moss_dy=0)
    draw_single_tetrapod(c, 40, 21, scale="front", variant=1, moss_dy=0)

    # --- 4) Crisp Sea-Foam Lace & Wet Specular Glints at Water Contact Line ---
    # Lapping white/aqua sea foam hugging the lit left/front concrete feet
    foam_pixels = [
        # Left back foot foam
        (4, 20, gls[4]), (5, 21, cw[5]), (6, 21, gls[6]), (7, 22, gls[4]),
        # Front-left pod left & center feet foam
        (11, 27, gls[5]), (12, 28, cw[5]), (13, 28, gls[6]), (14, 28, gls[4]),
        (19, 28, gls[3]), (20, 29, gls[5]), (21, 29, cw[4]),
        # Valley between front-left and front-right pods
        (29, 28, gls[4]), (30, 29, cw[5]), (31, 29, gls[5]), (32, 28, gls[3]),
        # Front-right pod feet foam
        (37, 29, gls[5]), (38, 29, cw[4]), (39, 28, gls[4]),
        (47, 28, gls[4]), (48, 28, gls[5]),
        # Right back foot foam glint
        (56, 19, gls[3]), (57, 20, gls[4]),
    ]
    for fx, fy, fc in foam_pixels:
        c.set(fx, fy, fc)

    # Extra crisp sun highlights on the foremost sculptural concrete ridges
    c.set(20, 13, R["white"][6])
    c.set(38, 13, R["white"][6])
    c.set(15, 24, con[6])
    c.set(33, 24, con[6])

    return c.save("jp-ogv2-rg-tetrapod.png")


# =============================================================================
# Shared Architectural Helpers for Japanese Apartment Ground-Floor Facades
# =============================================================================
def draw_potted_plant(
    c: Canvas,
    cx: int,
    y_bot: int,
    *,
    pot_style: str = "terracotta",
    flowers: bool = False,
) -> None:
    """Draw a crisp 3/4 potted entrance shrub with top-left light and cast shadow."""
    fol = R["foliage"]
    grn = R["green"]
    pot = R["rooftile"] if pot_style == "terracotta" else (R["tile"] if pot_style == "ceramic" else R["stone"])
    ink = R["ink"]

    # Ground shadow to bottom-right
    c.set(cx + 2, y_bot, ink[0])
    c.set(cx + 3, y_bot, ink[1])

    # Pot rim (y_bot-3) & tapered pot body (y_bot-2..y_bot)
    c.hline(cx - 2, cx + 2, y_bot - 3, pot[5])
    c.set(cx - 2, y_bot - 3, pot[6] if len(pot) > 6 else pot[5])
    c.set(cx + 2, y_bot - 3, pot[2])
    for dy, hw in [(-2, 2), (-1, 1), (0, 1)]:
        yy = y_bot + dy
        for dx in range(-hw, hw + 1):
            col = pot[4] if dx < 0 else (pot[3] if dx == 0 else pot[1])
            c.set(cx + dx, yy, col)
        c.set(cx - hw - 1, yy, pot[0])
        c.set(cx + hw + 1, yy, pot[0])

    # Rounded leafy crown (y_bot-8..y_bot-4)
    crown = [
        (-1, -8, fol[5]), (0, -8, fol[6]), (1, -8, fol[4]),
        (-2, -7, fol[5]), (-1, -7, fol[6]), (0, -7, grn[4]), (1, -7, fol[4]), (2, -7, fol[2]),
        (-3, -6, fol[3]), (-2, -6, fol[5]), (-1, -6, fol[4]), (0, -6, fol[3]), (1, -6, fol[2]), (2, -6, fol[1]), (3, -6, fol[0]),
        (-3, -5, fol[2]), (-2, -5, fol[4]), (-1, -5, fol[3]), (0, -5, fol[2]), (1, -5, fol[1]), (2, -5, fol[0]),
        (-2, -4, fol[1]), (-1, -4, fol[2]), (0, -4, fol[1]), (1, -4, fol[0]),
    ]
    for dx, dy, col in crown:
        c.set(cx + dx, y_bot + dy, col)
    if flowers:
        c.set(cx - 1, y_bot - 7, R["pink"][5])
        c.set(cx + 1, y_bot - 6, R["red"][4])


def draw_downpipe(c: Canvas, x: int, y_top: int, y_bot: int) -> None:
    """Draw a vertical Japanese cylindrical PVC/steel rainwater downpipe with brackets."""
    stl = R["steel"]
    kur = R["kuro"]
    for y in range(y_top, y_bot + 1):
        c.set(x, y, stl[5])
        c.set(x + 1, y, stl[2])
        if y in (y_top + 4, y_top + 15, y_top + 26):
            # Mounting collar clamp
            c.set(x - 1, y, kur[2])
            c.set(x, y, stl[6])
            c.set(x + 1, y, kur[3])
    # Drain shoe at bottom
    c.set(x, y_bot, stl[4])
    c.set(x + 1, y_bot, kur[1])


def draw_mailbox_bank(
    c: Canvas,
    x0: int,
    y0: int,
    cols_n: int = 3,
    rows_n: int = 3,
    *,
    slot_w: int = 4,
    slot_h: int = 3,
) -> None:
    """Draw a recessed brushed-stainless Japanese apartment mailbox bank (集合ポスト)."""
    stl = R["steel"]
    kur = R["kuro"]
    cw = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]

    total_w = cols_n * slot_w + 2
    total_h = rows_n * slot_h + 3
    x1 = x0 + total_w - 1
    y1 = y0 + total_h - 1

    # Projecting 3/4 dark metal rain hood above mailbox bank
    c.hline(x0 - 1, x1 + 1, y0 - 2, kur[5])
    c.set(x0 - 1, y0 - 2, kur[6])
    c.hline(x0 - 1, x1 + 1, y0 - 1, kur[2])
    c.hline(x0, x1, y0, kur[0])

    # Outer recessed stainless housing frame
    c.rect(x0, y0 + 1, x1, y1, kur[1])
    c.vline(x0, y0 + 1, y1, stl[4])
    c.hline(x0, x1, y1, stl[5])  # bottom stainless sill

    # Individual silver mail slots
    for r in range(rows_n):
        for col_i in range(cols_n):
            sx = x0 + 1 + col_i * slot_w
            sy = y0 + 1 + r * slot_h
            # Lit top-left brushed silver face
            for dy in range(slot_h):
                for dx in range(slot_w):
                    if dx == slot_w - 1 or dy == slot_h - 1:
                        c.set(sx + dx, sy + dy, stl[2])
                    elif dy == 0:
                        c.set(sx + dx, sy + dy, cw[5] if dx == 0 else stl[6])
                    else:
                        c.set(sx + dx, sy + dy, stl[5] if dx == 0 else stl[4])
            # Dark mail slit + tiny room plate / dial
            c.hline(sx + 1, sx + slot_w - 2, sy + 1, kur[1])
            if r == 1 and col_i == 0:
                # White postcard/flyer peeking out of one slot!
                c.set(sx + 1, sy + 1, wht[6])
            elif r == 0 and col_i == cols_n - 1:
                c.set(sx + 1, sy, red[4])  # red "no flyers" sticker
            else:
                c.set(sx, sy + 1, crm[5])  # tiny brass/cream room number tag


def draw_apartment_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    warm_lit: bool = False,
    grille: bool = True,
    sill_ramp: str = "concrete",
) -> None:
    """Draw a recessed 1F Japanese apartment window with sash, curtains, reflections & sill."""
    kur = R["kuro"]
    gls = R["glass"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    sill = R[sill_ramp]
    wht = R["white"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1

    # Deep outer wall reveal (top & left cast inner shadow from top-left sun)
    c.hline(x0, x1, y0, kur[0])
    c.vline(x0, y0, y1, kur[0])
    c.vline(x1, y0, y1, sill[2])

    # Anodized dark metal window frame
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, kur[2])
    c.hline(x0 + 1, x1 - 1, y0 + 1, kur[3])

    # Interior glass panes (split into left & right sliding sashes)
    mid_x = (x0 + x1) // 2
    for y in range(y0 + 2, y1 - 1):
        rel_y = y - (y0 + 2)
        for x in range(x0 + 2, x1 - 1):
            if x == mid_x:
                c.set(x, y, kur[2])  # center vertical sliding-sash mullion
                continue
            # Upper pleated blind / curtain header
            if rel_y <= 2:
                col = crm[5] if (x % 2 == 0) else crm[3]
            elif warm_lit:
                # Cozy warm backlit 1F apartment room behind curtains
                edge_curtain = (x in (x0 + 2, x0 + 3, x1 - 3, x1 - 2))
                if edge_curtain:
                    col = crm[4] if rel_y < 7 else crm[3]
                elif rel_y < 6:
                    col = yel[4] if ((x + y) % 3 != 0) else yel[5]
                else:
                    col = org[4] if rel_y < 10 else org[3]
            else:
                # Deep reflective blue-teal daytime apartment glass with curtain edges
                edge_curtain = (x in (x0 + 2, x1 - 2))
                if edge_curtain and rel_y < h - 6:
                    col = crm[3] if x == x0 + 2 else crm[2]
                else:
                    col = gls[2] if rel_y < 5 else (gls[1] if rel_y < 10 else gls[0])
            c.set(x, y, col)

    # Crisp diagonal sky specular glint across glass panes
    for d in range(min(5, h - 6)):
        gx = x0 + 3 + d
        gy = y0 + 4 + d
        if gx != mid_x and gx < x1 - 2 and gy < y1 - 2:
            c.set(gx, gy, wht[5] if warm_lit else gls[5])
            if gx + 1 != mid_x and gx + 1 < x1 - 2:
                c.set(gx + 1, gy, gls[6] if not warm_lit else yel[5])

    # Optional horizontal Japanese 1F security grille (面格子)
    if grille:
        for gy in range(y0 + h // 2, y1 - 1, 3):
            for gx in range(x0 + 1, x1):
                if gx % 3 == 0:
                    c.set(gx, gy, stl[5])
                else:
                    c.set(gx, gy, stl[3])

    # Projecting 3/4 stone/concrete window sill at y1..y1+1
    c.hline(x0 - 1, x1 + 1, y1, sill[6] if len(sill) > 6 else sill[5])
    c.set(x1 + 1, y1, sill[3])
    c.hline(x0 - 1, x1 + 1, y1 + 1, sill[3])
    c.hline(x0, x1 + 1, y1 + 2, sill[1])  # under-sill shadow


def draw_lobby_portal(
    c: Canvas,
    p0: int,
    *,
    style: str = "concrete",
) -> None:
    """Draw the 2-tile (32px wide: p0..p0+31) Japanese apartment lobby portal.

    STRICT ALIGNMENT CONTRACT matching `before_strip_4x.png`:
      - Portal outer frame spans p0 .. p0+31 (exactly 2 tiles = 32px)
      - Glass auto-lock double doors span p0+3 .. p0+22 (20px wide, center mullion p0+12..p0+13)
      - Intercom & security column spans p0+23 .. p0+29
      - Threshold entrance step spans p0 .. p0+31 at y=45..47
    """
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    ink = R["ink"]
    con = R["concrete"]
    stn = R["stone"]
    brk = R["brick"]
    ced = R["cedar"]
    kaw = R["kawara"]
    wd = R["wood"]

    p1 = p0 + 31
    d0 = p0 + 3   # exact glass double-door start (19 for L, 35 for 5-R, 51 for 6-R)
    d1 = p0 + 22  # exact glass double-door end   (38 for L, 54 for 5-R, 70 for 6-R)
    dm_l = p0 + 12
    dm_r = p0 + 13

    # --- 1) Portal Framing Pilasters & 3/4 Projecting Canopy (y=9..15) ---
    if style == "concrete":
        # Modern dark-steel & concrete cantilevered canopy (y=10..14)
        c.rect(p0 - 1, 10, p1 + 1, 12, kur[5])
        c.hline(p0 - 1, p1, 10, stl[6])  # bright 3/4 top front-left edge
        for x in range(p0, p1 + 1, 4):
            c.vline(x, 10, 12, kur[4])  # standing-seam canopy ribs
        c.hline(p0 - 1, p1 + 1, 13, kur[2])  # canopy fascia
        c.hline(p0 - 1, p1 + 1, 14, kur[0])  # canopy underside lip
        # Outer concrete portal jambs
        c.vline(p0, 14, 44, con[1])
        c.vline(p0 + 1, 14, 44, con[5])
        c.vline(p1, 14, 44, con[1])
        # Cast shadow to bottom-right of projecting canopy
        c.vline(p1 + 1, 11, 15, con[1])

    elif style == "brick":
        # Traditional-modern sloped kawara/copper 3/4 pent rooflet over brick portal (y=9..14)
        c.hline(p0 - 2, p1 + 2, 9, kaw[6])
        for y_r, col_a, col_b in [(10, kaw[5], kaw[4]), (11, kaw[4], kaw[3]), (12, kaw[3], kaw[2])]:
            for x in range(p0 - 2, p1 + 3):
                c.set(x, y_r, col_a if ((x - p0) % 3 != 2) else col_b)
        c.hline(p0 - 2, p1 + 2, 13, kur[2])  # eaves fascia
        c.hline(p0 - 1, p1 + 2, 14, brk[0])  # deep eaves shadow
        # Warm carved cedar/brass apartment nameplate centered on canopy fascia / header!
        c.rect(p0 + 7, 11, p0 + 19, 13, ced[2])
        c.hline(p0 + 7, p0 + 19, 11, ced[5])
        for nx in (p0 + 9, p0 + 11, p0 + 14, p0 + 16, p0 + 17):
            c.set(nx, 12, wht[6])  # crisp pixel apartment title lettering
        # Dressed pale stone portal jambs flanking the brick wall
        for y in range(14, 45):
            st_hi = stn[6] if (y % 4 != 0) else stn[4]
            st_mid = stn[4] if (y % 4 != 0) else stn[2]
            c.set(p0, y, brk[0])
            c.set(p0 + 1, y, st_hi)
            c.set(p1, y, st_mid)
            c.set(p1 + 1, y, brk[0])

    else:  # style == "manshon" (7-L stone-clad upscale condominium portal)
        # Grand projecting travertine-stone & bronze entablature (y=8..14)
        c.hline(p0 - 2, p1 + 2, 8, crm[6])
        c.rect(p0 - 2, 9, p1 + 2, 10, stn[6])
        c.hline(p0 - 2, p1 + 2, 11, kur[3])  # bronze trim band
        c.rect(p0 - 2, 12, p1 + 2, 13, stn[4])
        c.hline(p0 - 1, p1 + 2, 14, ink[1])
        # Brushed-gold manshon crest/nameplate on stone entablature (x: p0+8..p0+20)
        c.rect(p0 + 8, 11, p0 + 20, 13, wd[1])
        c.hline(p0 + 8, p0 + 20, 11, yel[4])
        for nx in (p0 + 10, p0 + 12, p0 + 14, p0 + 16, p0 + 18):
            c.set(nx, 12, yel[5])
        # Rusticated travertine-stone pilasters flanking portal
        for y in range(14, 45):
            joint = (y % 5 == 0)
            c.set(p0 - 1, y, stn[2])
            c.set(p0, y, stn[4] if joint else crm[6])
            c.set(p0 + 1, y, stn[3] if joint else stn[5])
            c.set(p1, y, stn[2] if joint else stn[4])
            c.set(p1 + 1, y, stn[0])

    # --- 2) Recessed Vestibule Soffit, Inner Shadow Jamb & Intercom Wall (p0+2..p1-1, y=15..44) ---
    vest_col = stl[2] if style == "concrete" else (stn[2] if style == "brick" else stn[3])
    vest_shd = kur[1] if style == "concrete" else stn[1]
    c.rect(p0 + 2, 15, p1 - 1, 44, vest_col)
    # Left vestibule reveal casts top-left shadow into the recessed alcove
    c.vline(p0 + 2, 15, 44, vest_shd)
    c.hline(p0 + 2, p1 - 1, 15, kur[0])

    # Warm glowing recessed ceiling downlight(s) in vestibule soffit
    c.hline(d0 + 6, d0 + 13, 15, yel[5])
    c.set(d0 + 5, 15, org[4])
    c.set(d0 + 14, 15, org[4])

    # --- 3) Auto-Lock Glass Double Doors + Transom (d0..d1, y=16..44) ---
    frame_dk = kur[1] if style != "manshon" else wd[1]
    frame_mid = kur[3] if style != "manshon" else wd[3]
    frame_hi = stl[4] if style != "manshon" else R["cha"][5]

    c.rect(d0, 16, d1, 44, frame_dk)
    c.hline(d0, d1, 16, frame_mid)
    c.hline(d0, d1, 20, frame_mid)  # horizontal transom bar

    # Upper glass transom (y=17..19)
    for y in range(17, 20):
        for x in range(d0 + 1, d1):
            if x in (dm_l, dm_r):
                c.set(x, y, frame_dk)
            elif style == "manshon":
                # Warm golden backlit manshon lobby chandelier glow
                c.set(x, y, yel[5] if (y == 17 and d0 + 5 <= x <= d1 - 5) else (yel[4] if y <= 18 else org[4]))
            else:
                # Subtle warm lobby ceiling fixture glow in center of dark glass transom
                c.set(x, y, yel[4] if (y == 17 and d0 + 7 <= x <= d0 + 12) else (gls[2] if y == 17 else gls[1]))

    # Main Left & Right Double Glass Door Leaves (y=21..42)
    for y in range(21, 43):
        for x in range(d0 + 1, d1):
            if x == dm_l:
                c.set(x, y, frame_hi if y < 38 else frame_mid)
                continue
            if x == dm_r:
                c.set(x, y, frame_dk)
                continue

            if style == "manshon":
                # Warm backlit luxury lobby interior visible through glass (smooth marble & wood bands, no 1px noise!)
                if y < 25:
                    col = yel[5] if (d0 + 5 <= x <= d1 - 5 and y <= 22) else yel[4]
                elif y < 32:
                    # Indoor lobby ornamental plant on left + warm travertine wall & sconce glow
                    if x in (d0 + 2, d0 + 3, d0 + 4) and 27 <= y <= 33:
                        col = R["foliage"][4] if (x == d0 + 2 and y < 30) else R["foliage"][2]
                    elif d0 + 6 <= x <= d1 - 6 and y < 29:
                        col = yel[4]
                    else:
                        col = org[4] if y < 30 else org[3]
                elif y < 37:
                    # Warm wood dado / reception counter inside lobby
                    col = R["cedar"][4] if y == 32 else R["cedar"][3]
                else:
                    # Smooth perspective polished lobby marble floor bands
                    col = crm[4] if (y in (37, 38, 41)) else crm[3]
            elif style == "brick":
                # Cozy warm-toned apartment lobby depth behind tinted glass
                if y < 25:
                    col = gls[3] if x < dm_l else gls[2]
                elif y < 31:
                    # Soft warm ceiling globe & vestibule wood trim visible inside
                    col = yel[3] if (y < 27 and d0 + 6 <= x <= d1 - 6) else gls[2]
                elif y < 37:
                    col = wd[3] if (d0 + 3 <= x <= d1 - 3 and y in (32, 33)) else gls[1]
                else:
                    col = gls[1] if x < dm_l else gls[0]
            else:
                # Crisp modern blue-teal security glass with subtle inner lobby depth
                if y < 25:
                    col = gls[3] if x < dm_l else gls[2]
                elif y < 35:
                    col = gls[2] if x < dm_l else gls[1]
                else:
                    col = gls[1] if x < dm_l else gls[0]
            c.set(x, y, col)

    # Diagonal specular glass reflection streaks across both leaves
    for s in range(6):
        c.set(d0 + 2 + s, 23 + s, wht[6] if style == "manshon" else gls[6])
        c.set(d0 + 3 + s, 23 + s, cw[5] if style == "manshon" else gls[4])
        if dm_r + 2 + s < d1:
            c.set(dm_r + 2 + s, 25 + s, wht[5] if style == "manshon" else gls[5])

    # Horizontal safety waist-bar / etching band & brushed stainless kickplates
    for x in range(d0 + 1, d1):
        if x not in (dm_l, dm_r):
            if style != "manshon":
                c.set(x, 33, gls[4])
            c.set(x, 43, stl[5] if x < dm_l else stl[4])
            c.set(x, 44, stl[3])

    # Gleaming vertical door pull handles on both leaves (d0+7..d0+8 and dm_r+2..dm_r+3, y=29..36)
    h_hi = yel[5] if style == "manshon" else wht[6]
    h_sh = yel[3] if style == "manshon" else stl[4]
    for hy in range(29, 37):
        c.set(dm_l - 2, hy, h_hi)
        c.set(dm_l - 1, hy, h_sh)
        c.set(dm_r + 1, hy, h_hi)
        c.set(dm_r + 2, hy, h_sh)

    # --- 4) Right Vestibule Wall: Auto-Lock Intercom, Camera & Room Directory (p0+24..p0+29) ---
    ix0 = p0 + 24
    # Upper brushed metal apartment number / directory plaque (y=19..23)
    c.rect(ix0, 19, ix0 + 4, 23, stl[5] if style != "manshon" else yel[4])
    c.rect(ix0 + 1, 20, ix0 + 3, 22, kur[2])
    c.set(ix0 + 1, 21, wht[6])
    c.set(ix0 + 3, 21, wht[5])

    # Auto-lock intercom & card-reader console (y=26..36)
    c.rect(ix0, 26, ix0 + 4, 36, kur[1])
    c.rect(ix0, 26, ix0 + 3, 35, stl[5])
    c.hline(ix0, ix0 + 3, 26, cw[5])
    # Camera lens & illuminated LCD screen
    c.set(ix0 + 1, 28, gls[0])
    c.set(ix0 + 2, 28, gls[5])
    # Keypad dots + green unlock LED + red call button
    c.set(ix0 + 1, 30, kur[2])
    c.set(ix0 + 2, 30, kur[2])
    c.set(ix0 + 1, 32, grn[4])
    c.set(ix0 + 2, 32, red[4])
    c.hline(ix0 + 1, ix0 + 2, 34, kur[2])

    # --- 5) Entrance Threshold Step at Exact Portal Columns (p0..p1, y=45..47) ---
    if style == "manshon":
        c.hline(p0, p1, 45, crm[6])
        c.hline(p0, p1, 46, stn[4])
    elif style == "brick":
        c.hline(p0, p1, 45, stn[6])
        c.hline(p0, p1, 46, stn[3])
    else:
        c.hline(p0, p1, 45, wht[5])
        c.hline(p0, p1, 46, con[4])
    # Non-slip step nosing grooves + dark rubber entrance mat edge at y=44
    c.hline(d0 + 1, d1 - 1, 44, kur[2])
    for tx in range(p0 + 2, p1 - 1, 4):
        c.set(tx, 45, stn[4] if style == "manshon" else con[5])
    c.hline(p0, p1, 47, ink[0])


# =============================================================================
# 2 & 3. jp-ogv2-sf-apartment-5-L.png & 5-R.png (80x48, 5x3)
#        Tiled concrete Japanese apartment facade (door L at x=16..47 / door R at x=32..63)
# =============================================================================
def gen_apartment_5(side: str) -> Path:
    W, H = 80, 48
    c = Canvas(W, H)
    con = R["concrete"]
    pav = R["pavement"]
    cw = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    gls = R["glass"]
    ink = R["ink"]

    p0 = 16 if side == "L" else 32  # EXACT door portal alignment: 16..47 for L, 32..63 for R

    # --- 1) Full-Width Cornice Cap (y=0..8) ---
    c.hline(0, W - 1, 0, ink[0])  # exact 2F-to-1F assembly seam
    c.hline(0, W - 1, 1, wht[5])  # bright top-left cornice lip
    for y in range(2, 5):
        base = con[6] if y == 2 else (con[5] if y == 3 else con[4])
        for x in range(W):
            # Subtle 16px precast expansion joints & weathered speckle
            if x % 16 == 0 and x > 0:
                c.set(x, y, con[3])
            elif (x * 7 + y * 13) % 19 == 0:
                c.set(x, y, con[6] if y > 2 else wht[5])
            else:
                c.set(x, y, base)
    c.hline(0, W - 1, 5, stl[5])  # metal flashing drip edge
    c.hline(0, W - 1, 6, con[3])  # cornice front fascia
    c.hline(0, W - 1, 7, con[2])
    c.hline(0, W - 1, 8, pav[1])  # under-cornice shadow lip

    # --- 2) Upper Ceramic-Tiled Concrete Wall (y=9..22) ---
    for y in range(9, 23):
        row_joint = (y % 3 == 0)
        for x in range(W):
            # Top-left lighting gradient across facade + crisp 5x3 ceramic mosaic tiles
            lit_bias = 1 if x < W // 2 else 0
            if y == 9:
                col = pav[2]
            elif row_joint or (x + (y // 3) * 2) % 5 == 0:
                col = cw[2 + lit_bias]
            else:
                col = cw[4] if (x < 28 and (x + y) % 7 == 0) else cw[3 + lit_bias]
            c.set(x, y, col)

    # Molded concrete waist belt-course (y=22..23)
    c.hline(0, W - 1, 22, wht[5])
    c.hline(0, W - 1, 23, con[2])

    # --- 3) Lower Darker Stone-Tile Dado & Plinth (y=24..47) ---
    for y in range(24, 45):
        joint_y = (y % 4 == 0)
        for x in range(W):
            if y == 24:
                col = pav[1]
            elif joint_y or ((x + (y // 4) * 3) % 6 == 0):
                col = pav[2]
            else:
                col = pav[4] if x < W // 2 else pav[3]
            c.set(x, y, col)

    # Grounded concrete plinth base (y=45..46) & bottom contact shadow (y=47)
    for x in range(W):
        block_joint = (x % 8 == 0)
        c.set(x, 45, pav[1] if block_joint else con[3])
        c.set(x, 46, pav[0] if block_joint else pav[2])
        c.set(x, 47, ink[0])

    # Crisp building outer corner bevels (left edge lit, right edge shaded + shadow)
    c.vline(0, 1, 46, wht[5] if True else con[5])
    for y in range(9, 46):
        c.set(0, y, cw[5] if y < 23 else pav[5])
        c.set(W - 2, y, cw[1] if y < 23 else pav[1])
        c.set(W - 1, y, pav[0])

    # --- 4) Side Bays (1-tile utility/louver bay + 2-tile mailbox & window bay) ---
    if side == "L":
        util_x = 0     # tile 0 (x=0..15)
        mail_x = 48    # tile 3 (x=48..63)
        win_x = 64     # tile 4 (x=64..79)
    else:
        win_x = 0      # tile 0 (x=0..15)
        mail_x = 16    # tile 1 (x=16..31)
        util_x = 64    # tile 4 (x=64..79)

    # A) 1-Tile Utility Bay: Wall-mounted electric/gas meter box + security-louver window
    ux = util_x + (3 if side == "L" else 2)
    # Upper utility meter cabinet (8x9)
    c.rect(ux, 12, ux + 7, 20, kur[1])
    c.rect(ux + 1, 13, ux + 6, 19, stl[5])
    c.hline(ux + 1, ux + 6, 13, cw[5])
    c.rect(ux + 2, 14, ux + 5, 16, gls[1])  # meter glass window
    c.set(ux + 3, 15, wht[6])                # spinning dial glint
    c.set(ux + 5, 17, stl[2])                # latch
    # Lower frosted bathroom/corridor louver window (ux..ux+8, y=26..36)
    c.rect(ux, 26, ux + 7, 35, kur[1])
    for ly in range(27, 35):
        c.hline(ux + 1, ux + 6, ly, gls[4] if (ly % 2 == 1) else gls[2])
    c.hline(ux - 1, ux + 8, 36, con[5])

    # B) 1-Tile Mailbox Alcove Bay (mail_x..mail_x+15): 3x3 stainless mailbox bank + notice board
    draw_mailbox_bank(c, mail_x + 1, 23, cols_n=3, rows_n=3, slot_w=4, slot_h=3)
    # Small tenant notice board above mailboxes (y=13..19)
    bx0 = mail_x + 2
    c.rect(bx0, 13, bx0 + 11, 19, R["cedar"][2])
    c.hline(bx0, bx0 + 11, 13, stl[5])
    c.rect(bx0 + 1, 14, bx0 + 10, 18, R["straw"][3])
    # Pinned flyers inside corkboard
    c.rect(bx0 + 2, 15, bx0 + 4, 17, wht[6])
    c.rect(bx0 + 6, 15, bx0 + 8, 16, R["yellow"][5])
    c.set(bx0 + 3, 15, R["red"][4])
    # Blue flyer-recycling box below mailbox bank
    c.rect(mail_x + 4, 38, mail_x + 10, 44, R["blue"][1])
    c.rect(mail_x + 5, 39, mail_x + 9, 43, R["blue"][3])
    c.hline(mail_x + 4, mail_x + 10, 38, R["blue"][5])
    c.set(mail_x + 7, 38, wht[6])  # paper sticking out

    # C) 1-Tile Ground-Floor Apartment Window Bay (win_x..win_x+15)
    wx0 = win_x + (2 if win_x == 0 else 1)
    draw_apartment_window(c, wx0, 13, 12, 20, warm_lit=True, grille=True, sill_ramp="concrete")

    # --- 5) 2-Tile Recessed Auto-Lock Lobby Portal (p0..p0+31) ---
    draw_lobby_portal(c, p0, style="concrete")

    # --- 6) Rainwater Downpipe & Potted Entrance Plants ---
    pipe_x = W - 4 if side == "L" else W - 3
    draw_downpipe(c, pipe_x, 6, 45)

    if side == "L":
        draw_potted_plant(c, 12, 45, pot_style="terracotta", flowers=False)
        draw_potted_plant(c, 62, 45, pot_style="ceramic", flowers=True)
    else:
        draw_potted_plant(c, 28, 45, pot_style="ceramic", flowers=True)
        draw_potted_plant(c, 67, 45, pot_style="terracotta", flowers=False)

    return c.save(f"jp-ogv2-sf-apartment-5-{side}.png")


# =============================================================================
# 4 & 5. jp-ogv2-sf-apartment-6-L.png & 6-R.png (96x48, 6x3)
#        Brick/ceramic tile apartment facade, covered lobby w/ nameplate &
#        mailbox rack, shuttered bike storage & side apartment windows
# =============================================================================
def draw_shuttered_bike_bay(c: Canvas, x0: int) -> None:
    """Draw a 2-tile (32px: x0..x0+31) shuttered apartment bicycle storage bay (駐輪場)."""
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    red = R["red"]
    tel = R["teal"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    ink = R["ink"]

    bx0 = x0 + 2
    bx1 = x0 + 29

    # Stone lintel & frame around bike bay (y=12..44)
    c.rect(bx0 - 1, 12, bx1 + 1, 44, stn[2])
    c.hline(bx0 - 1, bx1 + 1, 12, stn[6])
    c.vline(bx0 - 1, 12, 44, stn[5])

    # Recessed dark concrete bike bay interior (y=21..44)
    c.rect(bx0, 21, bx1, 44, asp[0])
    c.hline(bx0, bx1, 42, asp[2])
    c.hline(bx0, bx1, 43, asp[3])
    c.hline(bx0, bx1, 44, asp[1])
    # Subtle rear concrete wall & ceiling light strip inside bike bay
    c.rect(bx0 + 1, 21, bx1 - 1, 25, asp[1])
    c.hline(bx0 + 6, bx1 - 6, 21, crm[5])  # fluorescent tube glow

    # Partially lowered corrugated steel roll-up shutter at top (y=13..21)
    c.rect(bx0, 13, bx1, 15, stl[5])  # shutter hood box
    c.hline(bx0, bx1, 13, wht[5])
    for sy in range(16, 21):
        col = stl[4] if (sy % 2 == 0) else stl[2]
        c.hline(bx0, bx1, sy, col)
        c.set(bx0, sy, stl[5])
        c.set(bx1, sy, kur[1])
    c.hline(bx0, bx1, 21, kur[3])  # shutter bottom bar + cast shadow
    c.hline(bx0, bx1, 22, ink[0])

    # Small blue/white "駐輪場" sign plaque on upper shutter hood
    c.rect(bx0 + 2, 13, bx0 + 8, 15, R["blue"][3])
    c.hline(bx0 + 3, bx0 + 7, 14, wht[6])

    # Parked Commuter Bicycles (3 crisp 3/4 mamachari bikes angled into wheel racks!)
    bikes = [
        (bx0 + 5, red[4], red[2], True),
        (bx0 + 13, tel[4], tel[2], False),
        (bx0 + 21, crm[5], crm[3], False),
    ]
    for cx_b, frame_hi, frame_sh, has_bag in bikes:
        # Steel wheel-rack guide rails on concrete floor (y=42..44)
        c.hline(cx_b - 2, cx_b + 2, 43, stl[3])
        c.set(cx_b - 2, 43, yel[4])  # yellow rack bumper
        # Front wheel (angled 3/4 oval: x=cx_b-2..cx_b, y=35..43) + painted fender
        c.vline(cx_b - 2, 36, 42, asp[2])
        c.vline(cx_b - 1, 35, 43, stl[5])  # bright chrome rim & spokes
        c.set(cx_b - 1, 35, frame_hi)      # painted front mudguard top
        c.set(cx_b - 2, 36, frame_hi)
        c.vline(cx_b, 36, 42, asp[1])      # dark rubber tire side
        # Rear wheel tucked slightly right-back (x=cx_b+2..cx_b+3, y=34..41)
        c.vline(cx_b + 2, 35, 41, stl[3])
        c.vline(cx_b + 3, 35, 41, asp[2])
        c.set(cx_b + 3, 36, red[4])        # rear safety reflector
        # Step-through mamachari frame & chaincase (connecting fork -> bottom bracket -> rear)
        c.vline(cx_b - 1, 30, 35, stl[4])  # steering stem / fork
        c.set(cx_b, 35, frame_hi)
        c.set(cx_b, 36, frame_hi)
        c.set(cx_b + 1, 37, frame_hi)
        c.set(cx_b + 1, 38, stl[4])        # silver chain guard
        c.set(cx_b + 2, 36, frame_sh)
        c.set(cx_b + 2, 34, frame_hi)      # seat tube / rear carrier
        # Brown leather saddle (y=32..33)
        c.hline(cx_b + 1, cx_b + 3, 32, R["cedar"][4])
        c.hline(cx_b + 1, cx_b + 3, 33, R["wood"][1])
        # Front wire basket (x=cx_b-3..cx_b, y=30..33)
        c.rect(cx_b - 3, 30, cx_b, 33, stl[2])
        c.hline(cx_b - 3, cx_b, 30, stl[5])
        c.set(cx_b - 2, 32, stl[4])
        if has_bag:
            c.rect(cx_b - 2, 29, cx_b - 1, 30, crm[6])  # paper shopping bag peeking in basket!
        # Swept chrome mamachari handlebars & headlamp (y=28..29)
        c.set(cx_b - 3, 28, wht[6])
        c.hline(cx_b - 2, cx_b, 29, stl[6])
        c.set(cx_b + 1, 28, wht[5])
        c.set(cx_b - 3, 34, yel[5])        # tiny dynamo headlight glint


def gen_apartment_6(side: str) -> Path:
    W, H = 96, 48
    c = Canvas(W, H)
    stn = R["stone"]
    crm = R["cream"]
    kin = R["kinari"]
    brk = R["brick"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    ink = R["ink"]

    p0 = 16 if side == "L" else 48  # EXACT door portal alignment: 16..47 for L, 48..79 for R

    # --- 1) Cream/Stone Precast Cornice Cap (y=0..8) ---
    c.hline(0, W - 1, 0, ink[0])
    c.hline(0, W - 1, 1, crm[6])
    for y in range(2, 5):
        base = stn[6] if y == 2 else (stn[5] if y == 3 else stn[4])
        for x in range(W):
            if x % 16 == 0 and x > 0:
                c.set(x, y, stn[3])
            elif (x * 5 + y * 11) % 17 == 0:
                c.set(x, y, crm[6] if y == 2 else stn[5])
            else:
                c.set(x, y, base)
    c.hline(0, W - 1, 5, cha[3])  # warm bronze drip flashing
    c.hline(0, W - 1, 6, stn[3])
    c.hline(0, W - 1, 7, stn[2])
    c.hline(0, W - 1, 8, brk[0])  # deep cornice cast shadow

    # --- 2) Upper Warm Stucco/Tile Wall (y=9..20) ---
    for y in range(9, 21):
        for x in range(W):
            if y == 9:
                col = stn[2]
            else:
                lit_left = x < W // 2
                if (x + y * 3) % 11 == 0:
                    col = crm[6] if lit_left else kin[4]
                elif y % 4 == 0:
                    col = kin[3]
                else:
                    col = kin[5] if lit_left else kin[4]
            c.set(x, y, col)

    # Projecting stone dado belt-course (y=21..22)
    c.hline(0, W - 1, 21, stn[6])
    c.hline(0, W - 1, 22, brk[1])

    # --- 3) Warm Brick / Ceramic Tile Lower Wall (y=23..44) ---
    for y in range(23, 45):
        course = (y - 23) // 3
        is_mortar_h = ((y - 23) % 3 == 2)
        offset = 3 if (course % 2 == 1) else 0
        for x in range(W):
            is_mortar_v = ((x + offset) % 6 == 0)
            if y == 23:
                col = brk[1]
            elif is_mortar_h or is_mortar_v:
                col = stn[2] if y < 38 else brk[1]
            else:
                # Subtle natural variation across Japanese glazed reddish-brown wall bricks
                hval = (x * 7 + course * 13) % 7
                if (y - 23) % 3 == 0 and hval in (0, 1) and x < W - 12:
                    col = brk[5]  # top-lit brick bevel highlight
                elif hval in (2, 3):
                    col = cha[4] if x < W // 2 else cha[3]
                elif hval == 4:
                    col = brk[3]
                else:
                    col = brk[4] if x < (W * 2) // 3 else brk[3]
            c.set(x, y, col)

    # Dressed stone foundation plinth (y=45..46) & grounded bottom shadow (y=47)
    for x in range(W):
        j = (x % 8 == 0)
        c.set(x, 45, stn[1] if j else stn[4])
        c.set(x, 46, stn[0] if j else stn[2])
        c.set(x, 47, ink[0])

    # Left lit corner pilaster & right shaded corner pilaster
    for y in range(9, 46):
        c.set(0, y, crm[6] if y < 22 else brk[5])
        c.set(1, y, kin[4] if y < 22 else brk[4])
        c.set(W - 2, y, stn[2] if y < 22 else brk[1])
        c.set(W - 1, y, brk[0])

    # --- 4) Side Bays Arrangement ---
    if side == "L":
        # Left 1-tile window (0..15) | Portal (16..47) | Mailbox rack (48..63) | Shuttered Bike Storage (64..95)
        win_x = 2
        mail_x = 48
        bike_x = 64
        plant_x = 13
    else:
        # Shuttered Bike Storage (0..31) | Mailbox rack (32..47) | Portal (48..79) | Right 1-tile window (80..95)
        bike_x = 0
        mail_x = 32
        win_x = 81
        plant_x = 82

    # A) 1-Tile Side Apartment Window
    draw_apartment_window(c, win_x, 12, 12, 20, warm_lit=False, grille=True, sill_ramp="stone")

    # B) 1-Tile Covered Mailbox Rack & Tenant Directory Bay
    draw_mailbox_bank(c, mail_x + 1, 24, cols_n=3, rows_n=3, slot_w=4, slot_h=3)
    # Warm wood-framed glass community bulletin board above mailbox rack (y=12..19)
    bx0 = mail_x + 2
    c.rect(bx0, 12, bx0 + 11, 19, R["wood"][1])
    c.hline(bx0, bx0 + 11, 12, R["cedar"][5])
    c.rect(bx0 + 1, 13, bx0 + 10, 18, R["straw"][4])
    c.rect(bx0 + 2, 14, bx0 + 5, 17, wht[6])
    c.rect(bx0 + 7, 14, bx0 + 9, 16, R["pink"][5])
    c.hline(bx0 + 2, bx0 + 4, 15, R["blue"][3])

    # C) 2-Tile Shuttered Bicycle Storage Bay (駐輪場)
    draw_shuttered_bike_bay(c, bike_x)

    # --- 5) 2-Tile Covered Lobby Entrance w/ Nameplate (p0..p0+31) ---
    draw_lobby_portal(c, p0, style="brick")

    # --- 6) Downpipe & Potted Entrance Shrub ---
    draw_downpipe(c, W - 4 if side == "L" else 1, 6, 45)
    draw_potted_plant(c, plant_x, 45, pot_style="terracotta", flowers=True)

    return c.save(f"jp-ogv2-sf-apartment-6-{side}.png")


# =============================================================================
# 6. jp-ogv2-sf-apartment-7-L.png (112x48, 7x3)
#    Upscale stone-clad Japanese manshon ground facade (door L at x=16..47):
#    stone-clad lobby portal, warm backlit lobby interior, stainless mailbox
#    & parcel locker alcove, neat hedge planter & recessed 1F apartment windows
# =============================================================================
def draw_hedge_planter(c: Canvas, x0: int, x1: int, y_bot: int = 45) -> None:
    """Draw a sculpted 3/4 ashlar-stone planter box overflowing with trimmed green hedge."""
    stn = R["stone"]
    crm = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    ink = R["ink"]

    # Masoned stone planter box (y_bot-4..y_bot)
    c.hline(x0, x1, y_bot - 4, crm[6])  # bright 3/4 stone coping rim
    for y in range(y_bot - 3, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, stn[5])
            elif x == x1:
                c.set(x, y, stn[1])
            elif (x - x0) % 6 == 0:
                c.set(x, y, stn[2])
            else:
                c.set(x, y, stn[4] if y == y_bot - 3 else stn[3])
    # Cast shadow on right & bottom
    c.vline(x1 + 1, y_bot - 3, y_bot + 1, ink[1])

    # Trimmed lush boxwood/azalea hedge crown (y_bot-10..y_bot-5)
    for y in range(y_bot - 10, y_bot - 4):
        dy = y - (y_bot - 10)
        for x in range(x0, x1 + 1):
            # Scalloped organic top contour
            if dy == 0 and ((x % 5 in (0, 4)) or x in (x0, x1)):
                continue
            if dy == 1 and x in (x0, x1):
                c.set(x, y, fol[1])
                continue
            h = (x * 11 + y * 7) % 9
            if dy <= 1:
                col = fol[6] if h < 3 else (fol[5] if h < 7 else grn[4])
            elif dy <= 3:
                col = fol[5] if (h < 2 and x < (x0 + x1) // 2) else (fol[4] if h < 5 else (grn[3] if h < 7 else fol[3]))
            else:
                col = fol[2] if h < 5 else fol[1]
            if x >= x1 - 1 and dy >= 2:
                col = fol[1] if dy < 4 else fol[0]
            c.set(x, y, col)

    # Tasteful satsuki-azalea blossom clusters dotting the trimmed hedge
    for fx in range(x0 + 4, x1 - 3, 11):
        c.set(fx, y_bot - 8, pnk[5])
        c.set(fx + 1, y_bot - 7, red[4])
        if fx + 5 < x1 - 2:
            c.set(fx + 5, y_bot - 7, pnk[4])


def gen_apartment_7_left() -> Path:
    W, H = 112, 48
    c = Canvas(W, H)
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    gls = R["glass"]
    yel = R["yellow"]
    grn = R["green"]
    wht = R["white"]
    ink = R["ink"]

    p0 = 16  # EXACT door portal alignment: tiles 1..2 (x=16..47)

    # --- 1) Travertine Ashlar Cornice Cap (y=0..8) ---
    c.hline(0, W - 1, 0, ink[0])
    c.hline(0, W - 1, 1, wht[6])
    for y in range(2, 5):
        base = crm[6] if y == 2 else (stn[6] if y == 3 else stn[5])
        for x in range(W):
            if x % 16 == 0 and x > 0:
                c.set(x, y, stn[3])
            elif (x * 9 + y * 5) % 19 == 0:
                c.set(x, y, wht[6] if y == 2 else crm[5])
            else:
                c.set(x, y, base)
    c.hline(0, W - 1, 5, kur[3])   # dark bronze architectural trim
    c.hline(0, W - 1, 6, stn[4])
    c.hline(0, W - 1, 7, stn[2])
    c.hline(0, W - 1, 8, stn[0])

    # --- 2) Upper Dressed Ashlar Stone Facade (y=9..27) ---
    for y in range(9, 28):
        course = (y - 9) // 4
        h_joint = ((y - 9) % 4 == 3)
        offset = 5 if (course % 2 == 1) else 0
        for x in range(W):
            v_joint = ((x + offset) % 10 == 0)
            if y == 9:
                col = stn[2]
            elif h_joint or v_joint:
                col = stn[3] if x < W // 2 else stn[2]
            else:
                if (y - 9) % 4 == 0 and x < W - 16 and (x + course) % 3 == 0:
                    col = crm[6]
                else:
                    col = stn[6] if x < W // 2 else stn[5]
            c.set(x, y, col)

    # Molded stone stringcourse (y=28..29)
    c.hline(0, W - 1, 28, crm[6])
    c.hline(0, W - 1, 29, flg[2])

    # --- 3) Lower Charcoal-Granite Rusticated Stone Plinth Wall (y=30..46) ---
    for y in range(30, 47):
        course = (y - 30) // 4
        h_joint = ((y - 30) % 4 == 3)
        offset = 4 if (course % 2 == 1) else 0
        for x in range(W):
            v_joint = ((x + offset) % 8 == 0)
            if y == 30:
                col = flg[1]
            elif h_joint or v_joint:
                col = flg[1] if y < 44 else flg[0]
            else:
                col = flg[3] if (x < W // 2 and (y - 30) % 4 == 0) else flg[2]
            c.set(x, y, col)
    c.hline(0, W - 1, 47, ink[0])

    # Crisp left-lit & right-shaded building corner pilasters + bay pilaster between tile 3 & 4
    for y in range(9, 47):
        c.set(0, y, wht[6] if y < 29 else flg[4])
        c.set(1, y, stn[6] if y < 29 else flg[3])
        c.set(63, y, stn[3] if y < 29 else flg[1])
        c.set(64, y, crm[6] if y < 29 else flg[3])
        c.set(W - 2, y, stn[3] if y < 29 else flg[1])
        c.set(W - 1, y, stn[0])

    # --- 4) Left 1-Tile Bay (x=0..15): Glass-Block Lobby Sidelight + Small Hedge Planter ---
    # Vertical architectural glass-block sidelight window (x=4..11, y=12..32)
    c.rect(4, 12, 11, 32, kur[1])
    for gy in range(13, 32):
        for gx in range(5, 11):
            if (gy - 13) % 4 == 3 or gx == 8:
                c.set(gx, gy, stl[3])
            else:
                # Warm lobby glow blending with sky reflection in glass blocks
                c.set(gx, gy, yel[4] if ((gx + gy) % 3 == 0) else gls[4])
    c.hline(3, 12, 33, crm[6])
    draw_hedge_planter(c, 2, 13, y_bot=45)

    # --- 5) Tile 3 (x=48..63): Recessed Stainless Mailbox & Parcel-Locker Alcove ---
    c.rect(49, 11, 62, 44, kur[1])
    c.hline(49, 62, 11, kur[4])
    c.vline(49, 11, 44, kur[0])  # inner left reveal shadow
    c.rect(50, 12, 61, 43, stl[2])
    # Warm downlight inside mailbox alcove ceiling
    c.hline(53, 58, 12, yel[5])
    # Upper 3x3 stainless mailbox slots (x=50..57, y=15..25)
    for r in range(3):
        for col_i in range(2):
            sx = 50 + col_i * 4
            sy = 15 + r * 4
            c.rect(sx, sy, sx + 3, sy + 2, stl[5])
            c.hline(sx, sx + 3, sy, cw[5])
            c.hline(sx + 1, sx + 2, sy + 1, kur[1])
    # Lower & right stainless Automated Parcel Lockers (宅配ボックス, x=50..61, y=27..42)
    for lx0, lx1 in [(50, 55), (56, 61)]:
        for ly0, ly1 in [(27, 34), (35, 42)]:
            c.rect(lx0, ly0, lx1, ly1, stl[4])
            c.hline(lx0, lx1, ly0, cw[5])
            c.vline(lx0, ly0, ly1, stl[5])
            c.vline(lx1, ly0, ly1, kur[2])
            c.hline(lx0, lx1, ly1, kur[2])
            c.set(lx1 - 1, (ly0 + ly1) // 2, kur[1])  # electronic latch
    # Digital touch screen on upper-right locker column (x=58..61, y=15..25)
    c.rect(58, 15, 61, 25, stl[4])
    c.rect(59, 17, 60, 20, gls[5])
    c.set(59, 22, grn[4])
    c.hline(49, 62, 44, stn[5])

    # --- 6) Tiles 4..6 (x=64..111): Two Recessed 1F Manshon Windows + Continuous Hedge Planter ---
    draw_apartment_window(c, 67, 12, 17, 20, warm_lit=True, grille=False, sill_ramp="stone")
    draw_apartment_window(c, 89, 12, 17, 20, warm_lit=False, grille=False, sill_ramp="stone")
    # Decorative bronze balcony-guard rail bar across lower window pane
    for wx0 in (68, 90):
        c.hline(wx0, wx0 + 14, 28, kur[4])
        c.hline(wx0, wx0 + 14, 29, kur[1])

    # Neat continuous stone planter box with trimmed azalea/boxwood hedge (x=66..106, y=35..45)
    draw_hedge_planter(c, 66, 106, y_bot=45)

    # --- 7) 2-Tile Stone-Clad Manshon Lobby Portal w/ Warm Backlit Interior (x=16..47) ---
    draw_lobby_portal(c, p0, style="manshon")

    # --- 8) Right-Edge Cylindrical Rainwater Downpipe ---
    draw_downpipe(c, W - 4, 6, 45)

    return c.save("jp-ogv2-sf-apartment-7-L.png")


def main() -> None:
    paths = [
        gen_tetrapod(),
        gen_apartment_5("L"),
        gen_apartment_5("R"),
        gen_apartment_6("L"),
        gen_apartment_6("R"),
        gen_apartment_7_left(),
    ]
    for p in paths:
        im = Image.open(p)
        print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
