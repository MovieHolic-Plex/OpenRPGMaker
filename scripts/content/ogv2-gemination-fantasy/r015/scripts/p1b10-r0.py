import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}

def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.001, rx)
            dy = (y - cy) / max(0.001, ry)
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)

def draw_outlined_ellipse(img, cx, cy, rx, ry, outline_col, fill_col, hi_col=None):
    fill_ellipse(img, cx, cy, rx, ry, outline_col)
    if rx > 1 and ry > 1:
        fill_ellipse(img, cx, cy, rx - 1, ry - 1, fill_col)
    if hi_col and rx > 2 and ry > 2:
        fill_ellipse(img, cx - rx * 0.25, cy - ry * 0.25, max(1, rx * 0.45), max(1, ry * 0.4), hi_col)

def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_moonbeam_telescope():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    navy = P["navy"]
    blue = P["blue"]
    brass = P["yellow"]
    steel = P["steel"]
    glass = P["glass"]
    pave = P["pavement"]
    asph = P["asphalt"]

    # 1. Soft opaque contact shadow on floor (3/4 footprint of tripod)
    fill_ellipse(img, 24, 42, 16, 4.5, pave[1])
    fill_ellipse(img, 24, 42, 11, 3.0, asph[0])
    fill_ellipse(img, 10, 42, 3.5, 1.8, asph[0])
    fill_ellipse(img, 38, 41, 3.5, 1.8, asph[0])
    fill_ellipse(img, 25, 45, 3.5, 1.8, asph[0])

    def draw_brass_leg(x0, y0, x1, y1, rad=2.1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        if ny > 0:
            nx, ny = -nx, -ny
        # Pass 1: dark outline
        for i in range(steps + 1):
            t = i / steps
            px, py = x0 + dx * t, y0 + dy * t
            for oy in range(-3, 4):
                for ox in range(-3, 4):
                    if ox * ox + oy * oy <= (rad + 0.5) ** 2:
                        set_px(img, round(px + ox), round(py + oy), brass[0])
        # Pass 2: inner shading
        for i in range(steps + 1):
            t = i / steps
            px, py = x0 + dx * t, y0 + dy * t
            for oy in range(-3, 4):
                for ox in range(-3, 4):
                    if ox * ox + oy * oy <= (rad - 0.5) ** 2:
                        proj = ox * nx + oy * ny
                        if proj < -0.45:
                            col = brass[4]
                        elif proj < 0.25:
                            col = brass[3]
                        elif proj < 0.8:
                            col = brass[2]
                        else:
                            col = brass[1]
                        set_px(img, round(px + ox), round(py + oy), col)
        # Brass foot cap
        draw_outlined_ellipse(img, x1, y1, 2.6, 1.8, brass[0], brass[2], brass[4])

    # Back-right leg (drawn first for depth)
    draw_brass_leg(24, 26, 38, 40, 2.0)
    # Back-left leg
    draw_brass_leg(22, 26, 10, 41, 2.1)

    # Tripod horizontal spreader triangle/tray (visible 3/4 top plane)
    tray_pts = [(16, 34), (32, 33), (25, 37)]
    d = ImageDraw.Draw(img)
    d.polygon(tray_pts, fill=brass[2], outline=brass[0])
    draw_outlined_ellipse(img, 24, 34, 4.0, 2.2, brass[0], brass[3], brass[4])

    # Front-center leg (in front of spreader)
    draw_brass_leg(24, 27, 25, 44, 2.2)

    # Central tripod hub & altitude cradle (3/4 top plane + front volume)
    for y in range(23, 29):
        draw_outlined_ellipse(img, 23, y, 5.2, 2.8, brass[0], brass[1] if y > 25 else brass[2])
    draw_outlined_ellipse(img, 23, 23, 5.2, 2.8, brass[0], brass[3], brass[5])

    # U-fork yoke arms gripping tube
    for arm_x, arm_y in [(20, 20), (26, 21)]:
        for yy in range(arm_y, 25):
            for xx in range(arm_x - 2, arm_x + 3):
                is_edge = (xx == arm_x - 2 or xx == arm_x + 2 or yy == arm_y)
                set_px(img, xx, yy, brass[0] if is_edge else (brass[4] if xx < arm_x else brass[2]))

    # 2. Tilted Telescope Assembly
    # Axis from squat eyepiece (bottom-left) to flared silver lens hood (top-right)
    ax0, ay0 = 9.0, 27.0
    ax1, ay1 = 38.0, 10.0
    vx, vy = ax1 - ax0, ay1 - ay0
    L = math.hypot(vx, vy)
    ux, uy = vx / L, vy / L
    # Perpendicular vector pointing up-left (toward top-left light source)
    px_v, py_v = uy, -ux  # uy is negative, -ux is negative -> (-0.50, -0.86)

    def get_section(s):
        # Returns (radius, ramp_type) along axis s in [0, L]
        if s < 2.2:
            # Eyepiece rubber/steel cup rim
            return 3.0, "eyecup"
        elif s < 6.0:
            # Squat brass/steel eyepiece barrel
            return 2.6, "eyepiece"
        elif s < 8.2:
            # Brass focuser collar ring
            return 4.6, "brass_ring"
        elif s < 17.5:
            # Rear midnight-blue optical tube
            return 4.8 + (s - 8.2) * 0.08, "navy_tube"
        elif s < 20.0:
            # Center brass mounting saddle band
            return 6.0, "brass_ring"
        elif s < 26.5:
            # Forward midnight-blue optical tube
            return 5.6 + (s - 20.0) * 0.08, "navy_tube"
        elif s < 28.2:
            # Brass transition trim ring before silver hood
            return 6.6, "brass_ring"
        else:
            # Flared silver lens hood (s from 28.2 to ~33.6)
            t = (s - 28.2) / max(0.1, (L - 28.2))
            return 6.8 + t * 2.4, "silver_hood"

    # Bounding box scan to render clean pixel-accurate cylinder with material-specific outlines
    material_pixels = {}
    for y in range(2, 38):
        for x in range(2, 46):
            dx, dy = x - ax0, y - ay0
            s = dx * ux + dy * uy
            v = dx * px_v + dy * py_v  # positive = top-left (lit top plane), negative = bottom-right (shaded)
            if -0.8 <= s <= L + 0.5:
                sc = min(max(s, 0.0), L)
                rad, mat = get_section(sc)
                # Perspective foreshortening at rear end cap
                if s < 0.6 and abs(v) > rad * 0.85:
                    continue
                if abs(v) <= rad:
                    vn = v / max(0.1, rad)  # +1 at top-left edge, -1 at bottom-right edge
                    material_pixels[(x, y)] = (s, vn, rad, mat)

    # First write fill shades based on 3/4 top-down lighting (vn > 0.15 is top plane)
    for (x, y), (s, vn, rad, mat) in material_pixels.items():
        if mat == "navy_tube":
            if vn > 0.55:
                col = navy[4]
            elif vn > 0.18:
                col = navy[5]  # Strong top-plane specular band
            elif vn > -0.20:
                col = navy[3]
            elif vn > -0.60:
                col = navy[2]
            else:
                col = navy[1]
            # Subtle star/moonbeam fleck detail on midnight-blue tube
            if (x + y * 3) % 19 == 0 and -0.2 < vn < 0.5:
                col = blue[4]
        elif mat == "brass_ring":
            if vn > 0.50:
                col = brass[4]
            elif vn > 0.15:
                col = brass[5]
            elif vn > -0.25:
                col = brass[3]
            elif vn > -0.65:
                col = brass[2]
            else:
                col = brass[1]
        elif mat == "silver_hood":
            if vn > 0.55:
                col = steel[5]
            elif vn > 0.15:
                col = steel[6]
            elif vn > -0.25:
                col = steel[4]
            elif vn > -0.65:
                col = steel[3]
            else:
                col = steel[2]
        elif mat == "eyepiece":
            if vn > 0.35:
                col = brass[4]
            elif vn > -0.15:
                col = brass[3]
            elif vn > -0.6:
                col = brass[2]
            else:
                col = brass[1]
        else:  # eyecup
            if vn > 0.3:
                col = steel[4]
            elif vn > -0.3:
                col = steel[2]
            else:
                col = steel[1]
        set_px(img, x, y, col)

    # Material-specific dark outlines on exterior & major material transitions
    outline_map = {
        "navy_tube": navy[0],
        "brass_ring": brass[0],
        "silver_hood": steel[0],
        "eyepiece": brass[0],
        "eyecup": steel[0],
    }
    to_outline = []
    for (x, y), (s, vn, rad, mat) in material_pixels.items():
        is_border = False
        for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_i, ny_i) not in material_pixels:
                is_border = True
                break
        if is_border:
            to_outline.append((x, y, outline_map[mat]))
        else:
            # Thin dark seam at material boundaries
            for nx_i, ny_i in ((x - 1, y), (x, y - 1)):
                nmat = material_pixels[(nx_i, ny_i)][3]
                if nmat != mat:
                    if "brass_ring" in (mat, nmat):
                        to_outline.append((x, y, brass[0]))
                    elif "silver_hood" in (mat, nmat):
                        to_outline.append((x, y, steel[0]))

    for x, y, col in to_outline:
        set_px(img, x, y, col)

    # 3. Objective Lens Opening inside Flared Silver Hood (tilted 3/4 ellipse at ax1, ay1)
    # Ellipse major axis along (px_v, py_v) with radius 8.2, minor axis along (ux, uy) with radius 4.0
    for y in range(2, 22):
        for x in range(30, 47):
            dx, dy = x - ax1, y - ay1
            du = dx * ux + dy * uy
            dv = dx * px_v + dy * py_v
            ed = (du / 3.8) ** 2 + (dv / 8.2) ** 2
            if ed <= 1.0:
                if ed > 0.76:
                    set_px(img, x, y, steel[0])
                elif ed > 0.56:
                    # Inner silver bevel of flared hood
                    set_px(img, x, y, steel[2] if dv > 0 else steel[4])
                else:
                    # Deep glowing moonbeam glass lens recessed inside hood
                    g_ed = ((du + 0.5) / 2.6) ** 2 + ((dv - 0.3) / 6.0) ** 2
                    if g_ed > 1.0:
                        set_px(img, x, y, glass[0])
                    else:
                        if dv > 1.8 and du < 0.5:
                            col = glass[6]  # Crisp top-left crescent specular highlight
                        elif dv > 0.4:
                            col = glass[4]
                        elif dv > -1.8:
                            col = glass[3]
                        else:
                            col = glass[1]
                        set_px(img, x, y, col)
    # Extra sparkle dot on glass lens
    set_px(img, int(round(ax1 - 1)), int(round(ay1 - 3)), P["white"][6])
    set_px(img, int(round(ax1)), int(round(ay1 - 3)), glass[6])

    # 4. Small Finder Scope mounted on top-left plane of midnight-blue tube
    fx0, fy0 = 15.0, 17.5
    fx1, fy1 = 24.5, 12.0
    fsteps = 24
    for i in range(fsteps + 1):
        t = i / fsteps
        cx, cy = fx0 + (fx1 - fx0) * t, fy0 + (fy1 - fy0) * t
        for oy in range(-2, 3):
            for ox in range(-2, 3):
                if ox * ox + oy * oy <= 3.2:
                    set_px(img, round(cx + ox), round(cy + oy), navy[0])
    for i in range(fsteps + 1):
        t = i / fsteps
        cx, cy = fx0 + (fx1 - fx0) * t, fy0 + (fy1 - fy0) * t
        is_ring = (abs(t - 0.25) < 0.08 or abs(t - 0.75) < 0.08)
        set_px(img, round(cx), round(cy), brass[4] if is_ring else navy[4])
        set_px(img, round(cx), round(cy - 1), brass[5] if is_ring else navy[5])
        set_px(img, round(cx + 1), round(cy), brass[2] if is_ring else navy[2])
    # Tiny brass stalks connecting finder scope to main tube
    for st in (0.25, 0.75):
        sx = round(fx0 + (fx1 - fx0) * st + 1)
        sy = round(fy0 + (fy1 - fy0) * st + 2)
        set_px(img, sx, sy, brass[0])
        set_px(img, sx + 1, sy, brass[3])

    # 5. Squat Eyepiece Lens & Brass Focuser Knob at bottom-left
    draw_outlined_ellipse(img, 8.5, 27.5, 2.2, 3.0, steel[0], glass[3], glass[6])
    # Brass focuser wheel sticking out below focuser collar
    draw_outlined_ellipse(img, 16, 29, 2.2, 2.2, brass[0], brass[3], brass[5])

    #Brass locking thumbscrew on side of tripod yoke
    draw_outlined_ellipse(img, 24, 21, 2.0, 1.8, brass[0], brass[4], brass[5])

    return img


def draw_broom_sheaf():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(4207)
    yel = P["yellow"]
    straw = P["straw"]
    wood = P["wood"]
    cedar = P["cedar"]
    ink = P["ink"]
    pave = P["pavement"]
    concrete = P["concrete"]
    pink = P["pink"]
    asph = P["asphalt"]

    # Violet sash custom ramp built strictly from palette violet/plum shades
    sash_ramp = [
        ink[0],       # 0: #1a1226 (darkest outline)
        ink[1],       # 1: #2b203f (deep shadow)
        ink[2],       # 2: #3d2f52 (mid-dark violet)
        concrete[1],  # 3: #544c68 (muted violet mid)
        pave[3],      # 4: #767084 (soft lavender highlight)
        pink[3],      # 5: #c47088 (warm orchid silk glint)
    ]

    # 1. Floor Contact Shadow
    fill_ellipse(img, 16, 44, 13.5, 3.2, pave[1])
    fill_ellipse(img, 16, 44, 10.5, 2.2, asph[0])

    # 2. Three Crooked Broom Handles Fanning Upward (drawn before top bristle crown so they emerge cleanly)
    # Left handle: curves out to top-left
    left_pts = [(13, 21), (11, 16), (8, 12), (9, 7), (6, 3)]
    # Center handle: crooked S-bend upward-right
    mid_pts = [(16, 20), (15, 14), (17, 9), (16, 5), (17, 2)]
    # Right handle: bends out to right
    right_pts = [(19, 21), (21, 16), (24, 12), (23, 8), (26, 4)]

    def eval_polyline(pts, steps=40):
        res = []
        for seg in range(len(pts) - 1):
            x0, y0 = pts[seg]
            x1, y1 = pts[seg + 1]
            for i in range(steps):
                t = i / steps
                res.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        res.append(pts[-1])
        return res

    handles = [
        (eval_polyline(left_pts), wood, 1.9),
        (eval_polyline(right_pts), wood, 1.9),
        (eval_polyline(mid_pts), cedar, 2.0),  # Center handle slightly warmer wood for crisp separation
    ]

    # Pass 1: Wood outlines
    for curve, ramp, rad in handles:
        for cx, cy in curve:
            for oy in range(-3, 4):
                for ox in range(-3, 4):
                    if ox * ox + oy * oy <= (rad + 0.55) ** 2:
                        set_px(img, round(cx + ox), round(cy + oy), wood[0])

    # Pass 2: Wood cylindrical shading + crooked wood grain knots
    for idx, (curve, ramp, rad) in enumerate(handles):
        for step_i, (cx, cy) in enumerate(curve):
            for oy in range(-2, 3):
                for ox in range(-2, 3):
                    if ox * ox + oy * oy <= (rad - 0.35) ** 2:
                        if ox < 0 or (ox == 0 and oy < 0):
                            col = ramp[5]
                        elif ox == 0:
                            col = ramp[4]
                        else:
                            col = ramp[2]
                        if step_i % 17 == 0 and ox == 0:
                            col = ramp[1]  # Wood knot accent
                        set_px(img, round(cx + ox), round(cy + oy), col)
        # 3/4 Top-down cut end-cap ellipse on top of each broomstick
        tx, ty = curve[-1]
        draw_outlined_ellipse(img, tx, ty, 2.3, 1.6, wood[0], cedar[5], cedar[6])

    # 3. Golden Bristle Sheaf Body (Lower Skirt y=29..44 & Upper Flared Crown y=17..26)
    def bristle_half_width(y):
        if y < 22:
            # Top flared bristle crown
            return 8.5 - (22 - y) * 0.45
        elif y <= 28:
            # Cinched waist
            t = (y - 22) / 6.0
            return 8.5 - math.sin(t * math.pi) * 2.2
        else:
            # Broad bell-shaped floor-standing bundle
            t = (y - 28) / 15.0
            return 6.8 + math.pow(t, 0.8) * 6.0

    bristle_mask = set()
    for y in range(19, 45):
        hw = bristle_half_width(y)
        cx = 15.5
        for x in range(2, 30):
            dx = abs(x - cx)
            # Scalloped jagged straw tips at bottom hem (y >= 41)
            tuft_offset = ((x * 7) % 3) * 0.65 if y >= 40 else 0.0
            bottom_curve = 43.0 + math.sqrt(max(0.0, 1.0 - (dx / 13.0) ** 2)) * 1.5 - tuft_offset
            if dx <= hw and y <= bottom_curve:
                bristle_mask.add((x, y))

    # Render golden bristles with vertical straw strand texture & top-left 3/4 lighting
    for (x, y) in bristle_mask:
        hw = max(1.0, bristle_half_width(y))
        xn = (x - 15.5) / hw  # -1 left (lit), +1 right (shaded)
        strand = (x * 5 + (y // 3)) % 4

        if xn < -0.45:
            base_idx = 4 if strand != 0 else 5
        elif xn < 0.05:
            base_idx = 4 if strand % 2 == 0 else 3
        elif xn < 0.50:
            base_idx = 3 if strand != 1 else 2
        else:
            base_idx = 1 if strand == 0 else 2

        # Ambient occlusion shadow right under the broad violet sash
        if 29 <= y <= 31:
            base_idx = max(1, base_idx - 1)
        # Bright sunlit rim near top flare
        if y <= 22 and xn < 0.25:
            base_idx = min(5, base_idx + 1)

        col = yel[base_idx]
        # Occasional natural straw-toned fiber for rich bristle texture
        if strand == 3 and 33 <= y <= 41 and -0.4 < xn < 0.5:
            col = straw[min(4, base_idx)]
        set_px(img, x, y, col)

    # Dark golden-brown outline around bristle bundle
    for (x, y) in list(bristle_mask):
        for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_i, ny_i) not in bristle_mask:
                set_px(img, x, y, yel[0])
                break
        # Vertical dark bristle splits near the bottom hem
        if y >= 37 and (x % 3 == 0) and (y + x) % 4 == 0 and 5 < x < 26:
            set_px(img, x, y, yel[1] if x < 16 else yel[0])

    # 4. Prominent 3/4 Top Plane of the Bristle Sheaf Crown (y=16..22)
    # Shows the thick circular top cross-section of bundled golden straw fanning around the 3 handles
    draw_outlined_ellipse(img, 15.5, 19.5, 8.5, 3.6, yel[0], yel[3])
    fill_ellipse(img, 14.8, 19.2, 6.8, 2.5, yel[4])
    fill_ellipse(img, 13.5, 18.8, 4.2, 1.5, yel[5])

    # Re-stamp the 3 handle sockets emerging out of the top bristle crown with dark seating collars
    socket_coords = [(12.4, 19.5, wood), (15.8, 18.8, cedar), (19.4, 19.6, wood)]
    for sx, sy, ramp in socket_coords:
        # Tight straw socket ring
        fill_ellipse(img, sx, sy + 0.6, 2.5, 1.4, yel[0])
        # Redraw lower handle shaft rising upward out of socket so it sits cleanly in front of rear bristle rim
        for dy in range(0, 6):
            yy = int(round(sy - dy))
            xx_c = int(round(sx + ( -0.35 * dy if sx < 14 else (0.35 * dy if sx > 18 else -0.05 * dy))))
            set_px(img, xx_c - 2, yy, wood[0])
            set_px(img, xx_c - 1, yy, ramp[5])
            set_px(img, xx_c, yy, ramp[4])
            set_px(img, xx_c + 1, yy, ramp[2])
            set_px(img, xx_c + 2, yy, wood[0])

    # Add a few crisp front bristle tips overlapping the very base of the handles for organic bundling
    for tx, ty, c in [(11, 19, yel[5]), (14, 20, yel[4]), (17, 20, yel[4]), (20, 20, yel[3]), (15, 21, yel[5])]:
        set_px(img, tx, ty, c)

    # 5. Broad Violet Sash Cinched Around the Waist (y=23..30, curved 3/4 cylinder wrap)
    sash_pixels = set()
    for x in range(8, 24):
        dx = (x - 15.5) / 7.5
        curve_y = 1.6 * (1.0 - dx * dx)  # Curves downward in front for 3/4 perspective
        y_top = int(round(23.2 + curve_y))
        y_bot = int(round(28.4 + curve_y))
        for y in range(y_top, y_bot + 1):
            sash_pixels.add((x, y, y - y_top, y_bot - y_top, dx))

    for (x, y, ry, h_sash, dx) in sash_pixels:
        if ry == 0 or ry == h_sash or x == 8 or x == 23:
            col = sash_ramp[0]
        elif ry == 1:
            # Top visible edge/fold of the broad sash catching top-left light
            col = sash_ramp[4] if dx < 0.25 else sash_ramp[3]
        elif ry == 3 and -0.5 < dx < 0.3:
            # Pleated cloth fold highlight across front
            col = sash_ramp[4] if dx < -0.1 else sash_ramp[3]
        else:
            if dx < -0.35:
                col = sash_ramp[3]
            elif dx < 0.25:
                col = sash_ramp[2]
            else:
                col = sash_ramp[1]
        set_px(img, x, y, col)

    # Prominent tied violet sash knot on front-right (cx=18, cy=27) + two draping tails
    # Tails hanging down over the golden skirt
    tail1 = [(17, 29), (16, 31), (15, 33), (15, 35), (14, 37)]
    tail2 = [(19, 29), (20, 31), (21, 33), (21, 35), (22, 36)]
    for t_idx, tail in enumerate([tail1, tail2]):
        for i, (tx, ty) in enumerate(tail):
            for ox in range(-2, 3):
                if abs(ox) == 2 or i == len(tail) - 1:
                    set_px(img, tx + ox, ty, sash_ramp[0])
                else:
                    if ox < 0:
                        col = sash_ramp[4] if t_idx == 0 else sash_ramp[3]
                    elif ox == 0:
                        col = sash_ramp[2]
                    else:
                        col = sash_ramp[1]
                    set_px(img, tx + ox, ty, col)
        # Swallowtail notch outline at end
        ex, ey = tail[-1]
        set_px(img, ex - 1, ey + 1, sash_ramp[0])
        set_px(img, ex + 1, ey + 1, sash_ramp[0])

    # Plump sash knot
    draw_outlined_ellipse(img, 18, 27, 3.2, 2.6, sash_ramp[0], sash_ramp[2], sash_ramp[4])
    set_px(img, 17, 26, sash_ramp[5])  # Silk specular glint on knot top-left

    return img


def draw_seven_leaf_fan():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    teal = P["teal"]
    glass = P["glass"]
    bronze = P["floorwood"]
    wood = P["wood"]
    gold = P["yellow"]
    pave = P["pavement"]
    asph = P["asphalt"]

    # 1. Floor Contact Shadow under Low Bronze Cradle
    fill_ellipse(img, 24, 29, 17.5, 2.5, pave[1])
    fill_ellipse(img, 24, 29, 13.0, 1.6, asph[0])

    # 2. Back Rim of Low Bronze Cradle (3/4 top-down slot behind the fan)
    d = ImageDraw.Draw(img)
    # Rear top deck of bronze cradle visible behind/around fan base
    d.rectangle([10, 23, 37, 26], fill=bronze[3], outline=bronze[0])
    d.line([(11, 24), (36, 24)], fill=bronze[4])
    # Recessed dark cradle slot where the fan sits
    d.rectangle([13, 25, 34, 26], fill=wood[0])

    # 3. Seven Scalloped Turquoise Panels Converging at Pivot (cx=23.5, cy=25.0)
    px_c, py_c = 23.5, 25.0
    # 7 panels spanning 168 degrees (-174 deg to -6 deg)
    start_deg = -174.0
    total_span = 168.0
    panel_span = total_span / 7.0  # 24 degrees per panel

    # Map each pixel inside the open fan to its panel index (0..6) and normalized coordinates
    fan_map = {}
    for y in range(1, 27):
        for x in range(1, 47):
            dx = x - px_c
            dy = (y - py_c) * 1.06  # Slight vertical foreshortening for 3/4 tilt
            r = math.hypot(dx, dy)
            if r < 3.5:
                continue
            ang = math.degrees(math.atan2(dy, dx))  # -180..180, up is -90
            if start_deg <= ang <= start_deg + total_span:
                rel_ang = ang - start_deg
                p_idx = min(6, int(rel_ang // panel_span))
                local_t = (rel_ang - p_idx * panel_span) / panel_span  # 0.0 to 1.0 across leaf width

                # Outer scalloped petal curve for each individual leaf
                # Center panels stand tall (~22.8px), outer side panels flare wide (~22.5px)
                ang_rad = math.radians(ang)
                horiz_stretch = 1.0 + 0.07 * abs(math.cos(ang_rad))
                sc_arch = math.sin(local_t * math.pi)
                r_max = (19.2 + 3.4 * (sc_arch ** 0.75)) * horiz_stretch

                if r <= r_max:
                    fan_map[(x, y)] = (p_idx, local_t, r, r_max, ang)

    # Render turquoise panels with 3/4 top-plane arch thickness + crisp radial overlap shading
    for (x, y), (p_idx, local_t, r, r_max, ang) in fan_map.items():
        dist_from_outer = r_max - r

        # Global top-left lighting bias: left/upper panels (0..3) receive stronger direct light
        panel_light_bias = 1 if p_idx <= 2 else (0 if p_idx <= 4 else -1)

        if dist_from_outer <= 1.05:
            # Dark turquoise outer scalloped outline
            col = teal[0]
        elif dist_from_outer <= 2.9:
            # Thick 3/4 top-plane scalloped bevel rim along the top/outer arch of every leaf
            if p_idx <= 4 and local_t < 0.78:
                col = teal[5]
            else:
                col = teal[4]
        else:
            # Leaf face with overlapping pleated depth (each leaf casts a shadow on the neighbor edge)
            if local_t < 0.14:
                # Crease / rib boundary between adjacent panels
                col = teal[1] if p_idx > 0 else teal[0]
            elif local_t < 0.45:
                # Lit left-ward half of individual scalloped panel
                idx = min(5, 4 + max(0, panel_light_bias))
                # Bright specular sheen near upper arch
                if r > r_max * 0.62 and p_idx <= 3:
                    idx = 5
                col = teal[idx]
            elif local_t < 0.78:
                # Mid-tone turquoise body
                idx = max(2, min(4, 3 + panel_light_bias))
                col = teal[idx]
            else:
                # Shaded right-ward fold of panel
                idx = max(1, min(3, 2 + min(0, panel_light_bias)))
                col = teal[idx]

            # Inner decorative concentric turquoise/gold accent arc mid-way up the fan
            if abs(r - 12.2) < 0.65:
                col = teal[5] if local_t < 0.55 else teal[2]

        set_px(img, x, y, col)

    # Ensure outer perimeter of entire fan is cleanly outlined in teal[0]
    for (x, y), (p_idx, local_t, r, r_max, ang) in list(fan_map.items()):
        for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_i, ny_i) not in fan_map and ny_i < 25:
                set_px(img, x, y, teal[0])
                break

    # Draw 6 crisp structural rib lines between the 7 panels converging toward the gold pivot
    for rib_i in range(1, 7):
        rib_deg = start_deg + rib_i * panel_span
        rad_a = math.radians(rib_deg)
        ca, sa = math.cos(rad_a), math.sin(rad_a)
        for step in range(12, 41):
            rr = step * 0.5
            rx = int(round(px_c + ca * rr))
            ry = int(round(py_c + (sa * rr) / 1.06))
            if (rx, ry) in fan_map:
                # Dark teal seam with gold rib inlay near the pivot
                if rr < 9.5:
                    set_px(img, rx, ry, gold[3] if rib_i <= 3 else gold[2])
                else:
                    set_px(img, rx, ry, teal[0] if rr > 15.5 else teal[1])

    # 4. Front Wall & Ornate Feet of Low Bronze Cradle (3/4 top-down front face + top lip)
    # Left & right raised bronze end-posts gripping the fan frame
    for post_x, is_left in [(9, True), (35, False)]:
        # Top plane of post (y=21..23)
        d.rectangle([post_x, 21, post_x + 3, 23], fill=bronze[4] if is_left else bronze[3], outline=bronze[0])
        set_px(img, post_x + 1, 22, bronze[5] if is_left else bronze[4])
        # Front face of post (y=23..28)
        d.rectangle([post_x, 23, post_x + 3, 28], fill=bronze[2] if is_left else bronze[1], outline=bronze[0])
        set_px(img, post_x + 1, 24, bronze[3] if is_left else bronze[2])
        set_px(img, post_x + 1, 25, bronze[3] if is_left else bronze[2])

    # Front horizontal bronze cradle beam (y=25..28) with visible top bevel at y=25
    for x in range(12, 36):
        set_px(img, x, 24, bronze[0])
        # Top bevel of front cradle wall
        set_px(img, x, 25, bronze[5] if x < 24 else bronze[4])
        # Front vertical face of bronze cradle
        set_px(img, x, 26, bronze[3] if x < 25 else bronze[2])
        set_px(img, x, 27, bronze[2] if x < 25 else bronze[1])
        set_px(img, x, 28, bronze[0])

    # Splayed low bronze feet at bottom corners (left x=8..13, right x=34..39)
    for fx0, fx1, lit in [(8, 13, True), (34, 39, False)]:
        d.rectangle([fx0, 27, fx1, 29], fill=bronze[3] if lit else bronze[1], outline=bronze[0])
        set_px(img, fx0 + 1, 28, bronze[4] if lit else bronze[2])
        set_px(img, fx0 + 2, 28, bronze[3] if lit else bronze[2])

    # 5. Broad Gold Pivot Medallion Near the Floor (cx=23.5, cy=24.2)
    # Semicircular/elliptical ornate gold boss uniting all 7 turquoise panels inside the cradle
    fill_ellipse(img, 23.5, 24.5, 6.2, 4.5, gold[0])
    fill_ellipse(img, 23.5, 24.4, 5.2, 3.6, gold[2])
    fill_ellipse(img, 23.0, 23.8, 4.0, 2.7, gold[3])
    fill_ellipse(img, 22.4, 23.2, 2.6, 1.8, gold[4])
    set_px(img, 21, 22, gold[5])
    set_px(img, 22, 22, gold[5])
    set_px(img, 21, 23, gold[5])

    # Central gold rivet pin with turquoise cabochon jewel
    draw_outlined_ellipse(img, 23.5, 24.2, 2.0, 1.6, gold[0], teal[4], teal[5])

    # Clean bottom trim of gold pivot resting neatly in the bronze cradle lip
    for x in range(18, 30):
        set_px(img, x, 27, bronze[0])
        set_px(img, x, 28, bronze[1] if x > 23 else bronze[2])
        set_px(img, x, 29, bronze[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-moonbeam-telescope": (draw_moonbeam_telescope(), (48, 48)),
        "fa-broom-sheaf": (draw_broom_sheaf(), (32, 48)),
        "fa-seven-leaf-fan": (draw_seven_leaf_fan(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()