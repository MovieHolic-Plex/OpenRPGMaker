import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_HEX = {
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}

def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)

def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)

def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)

def verify_sprite(img, expected_w, expected_h, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: size mismatch, expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at {(x, y)}")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: forbidden RGB {(r, g, b)} at {(x, y)}")


# ---------------------------------------------------------------------------
# 1. fa-wild-bamboo-shoots (32x16)
# Three thick bamboo shoots push directly out of the earth, their pointed
# brown sheaths overlapping in bands below fresh green tips.
# ---------------------------------------------------------------------------
def make_bamboo_shoots():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = PAL["soil"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    straw = PAL["straw"]

    # Base soft contact shadow & pushed earth mound (3/4 top plane + front rim)
    draw_ellipse_filled(img, 16, 13, 14.2, 2.2, soil[0])
    draw_ellipse_filled(img, 16, 12, 13.5, 2.4, soil[1])
    draw_ellipse_filled(img, 15.5, 11.4, 12.2, 1.9, soil[2])
    draw_ellipse_filled(img, 14.5, 10.9, 9.8, 1.3, soil[3])
    # Top-left sunlit dirt crumbs
    for px, py in [(5, 11), (6, 10), (8, 10), (11, 10), (14, 10), (19, 10), (23, 11)]:
        put(img, px, py, soil[4])
    for px, py in [(7, 13), (12, 14), (17, 14), (22, 13), (26, 13), (4, 13)]:
        put(img, px, py, soil[0])
    for px, py in [(9, 13), (15, 13), (20, 13), (24, 12)]:
        put(img, px, py, soil[1])

    def draw_shoot(cx, base_y, top_y, half_w_base):
        h = base_y - top_y
        # First pass: solid shoot cone silhouette with 3/4 shading
        for y in range(top_y, base_y + 1):
            t = (y - top_y) / max(1, h)
            # Thick rounded conical profile
            hw = max(1, int(round(0.9 + (half_w_base - 0.9) * (t ** 0.72))))
            x1 = cx - hw
            x2 = cx + hw
            is_green_tip = (t < 0.34)

            for x in range(x1, x2 + 1):
                rel = (x - x1) / max(1, (x2 - x1))
                if x == x1 or x == x2 or y == top_y:
                    # Material outline
                    put(img, x, y, fol[0] if is_green_tip else cha[0])
                elif y == base_y:
                    put(img, x, y, soil[0])
                else:
                    if is_green_tip:
                        # Fresh green tip (3/4 top-left lit)
                        if rel < 0.35:
                            c = fol[6] if t < 0.22 else fol[5]
                        elif rel < 0.68:
                            c = fol[5] if t < 0.18 else fol[4]
                        else:
                            c = fol[3] if rel < 0.85 else fol[2]
                        put(img, x, y, c)
                    else:
                        # Brown overlapping sheath body
                        if rel < 0.28:
                            c = cha[6]
                        elif rel < 0.55:
                            c = cha[5]
                        elif rel < 0.80:
                            c = cha[3]
                        else:
                            c = cha[2]
                        put(img, x, y, c)

        # Second pass: 3/4 overlapping pointed brown sheath bands + fresh green inner leaf folds
        # Top-plane inner whorl visibility (3/4 perspective cue on tip crown)
        put(img, cx - 1, top_y + 1, fol[6])
        put(img, cx, top_y + 1, fol[5])
        if top_y + 2 < base_y:
            put(img, cx - 1, top_y + 2, fol[6])
            put(img, cx, top_y + 2, straw[5])  # pale chartreuse core fold
            put(img, cx + 1, top_y + 2, fol[3])

        # Overlapping V-shaped / diagonal sheath bracts wrapping around the cylinder
        band_rows = []
        if h >= 10:
            band_rows = [top_y + 4, top_y + 7, top_y + 10]
        elif h >= 8:
            band_rows = [top_y + 3, top_y + 6, top_y + 8]
        else:
            band_rows = [top_y + 3, top_y + 5]

        for idx, by in enumerate(band_rows):
            if by >= base_y:
                continue
            t = (by - top_y) / max(1, h)
            hw = max(1, int(round(0.9 + (half_w_base - 0.9) * (t ** 0.72))))
            # Alternating left-over-right and right-over-left pointed sheath tips
            peak_x = cx - 1 if idx % 2 == 0 else cx + 1
            # Pointed tip poking upward into green/upper zone
            put(img, peak_x, by - 2, cha[1])
            put(img, peak_x, by - 1, cha[6] if idx % 2 == 0 else cha[5])
            if peak_x - 1 >= cx - hw + 1:
                put(img, peak_x - 1, by - 1, cha[5])
            if peak_x + 1 <= cx + hw - 1:
                put(img, peak_x + 1, by - 1, cha[2])

            # Curved 3/4 band seam (curves downward toward front center/sides)
            for dx in range(-hw + 1, hw):
                px = cx + dx
                curve_y = by + (1 if abs(dx) <= 1 else 0)
                if curve_y < base_y:
                    # Dark crease under overlapping sheath edge
                    put(img, px, curve_y, cha[1] if dx >= 0 else cha[2])
                    # Bright sunlit rim on top edge of lower sheath
                    if curve_y + 1 < base_y:
                        rim_c = cha[7] if dx < 0 else (cha[5] if dx == 0 else cha[3])
                        put(img, px, curve_y + 1, rim_c)

        # Striated vertical husk fibers & dark speckled hairs
        for y in range(top_y + 4, base_y):
            if (y + cx) % 2 == 0:
                put(img, cx - 1, y, cha[6])
            if (y + cx) % 3 == 0 and cx + 1 < cx + half_w_base:
                put(img, cx + 1, y, cha[1])

    # Back-right medium-thick shoot (drawn first so center/left overlap naturally)
    draw_shoot(cx=23, base_y=12, top_y=3, half_w_base=4.2)

    # Left sturdy shoot
    draw_shoot(cx=8, base_y=12, top_y=2, half_w_base=4.4)

    # Center-front hero thick bamboo shoot (tallest & widest, foreground 3/4 overlap)
    draw_shoot(cx=15, base_y=14, top_y=1, half_w_base=5.2)

    # Extra pushed-up soil clods & tiny moss flecks overlapping the base of the shoots
    clods = [
        (4, 12, soil[3]), (5, 13, soil[2]), (6, 13, soil[1]),
        (9, 13, soil[3]), (10, 13, soil[2]),
        (12, 14, soil[3]), (13, 14, soil[4]), (14, 15, soil[1]), (15, 15, soil[0]),
        (16, 15, soil[1]), (17, 14, soil[2]), (18, 14, soil[1]),
        (20, 13, soil[3]), (21, 13, soil[2]), (25, 13, soil[1]), (26, 12, soil[2]),
        (11, 13, moss[2]), (19, 13, moss[1])
    ]
    for x, y, c in clods:
        put(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# 2. fa-cypress-knees (32x32)
# Three blunt woody knees rise from one muddy root ridge, with fluted
# cinnamon sides and uneven rounded tips.
# ---------------------------------------------------------------------------
def make_cypress_knees():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    floorw = PAL["floorwood"]
    moss = PAL["moss"]

    # 1. Contact shadow & one continuous muddy root ridge across bottom (y=20..30)
    # Shadow footprint
    draw_ellipse_filled(img, 16, 27.5, 14.5, 3.2, soil[0])
    draw_ellipse_filled(img, 9, 26.5, 7.5, 2.8, soil[0])
    draw_ellipse_filled(img, 23, 26.5, 7.5, 2.8, soil[0])

    # Muddy root ridge body (3/4 top plane y=21..25, steep muddy front face y=25..29)
    for y in range(20, 30):
        for x in range(1, 31):
            # Wavy organic ridge contour connecting all three knees
            ridge_center_y = 24.8 + 1.2 * math.sin((x - 4) * 0.25)
            half_thick = 3.8 - 0.018 * ((x - 16) ** 2)
            if half_thick < 1.6:
                half_thick = 1.6
            dy = y - ridge_center_y
            if abs(dy) <= half_thick:
                if abs(dy) > half_thick - 0.85 or x in (1, 30):
                    put(img, x, y, soil[0])
                else:
                    # 3/4 lighting: upper half is visible top plane of root ridge, lower half is front mud slope
                    if dy < -0.8:
                        c = soil[4] if x < 18 else soil[3]
                    elif dy < 0.6:
                        c = soil[3] if (x + y) % 3 != 0 else soil[4]
                    elif dy < 1.9:
                        c = soil[2]
                    else:
                        c = soil[1]
                    put(img, x, y, c)

    # Exposed wet woody lateral root tendons snaking along the muddy ridge
    root_veins = [
        [(3, 25), (4, 24), (5, 24), (6, 23)],
        [(11, 25), (12, 25), (13, 26), (14, 26)],
        [(18, 26), (19, 25), (20, 25), (21, 24)],
        [(26, 24), (27, 25), (28, 25), (29, 26)]
    ]
    for vein in root_veins:
        for vx, vy in vein:
            put(img, vx, vy, cha[3])
            put(img, vx, vy - 1, cha[5])
            put(img, vx, vy + 1, wood[1])

    def draw_knee(cx, top_y, base_y, w_top, w_base, flutes, tip_bumps):
        """
        Draws a 3/4 top-down blunt woody cypress knee with an uneven rounded
        top plane (~28% visible crown + dome) and fluted cinnamon bark sides.
        """
        h = base_y - top_y
        crown_h = max(4, int(round(h * 0.28)))

        # Build left/right silhouette bounds per row, flaring at root buttresses
        bounds = {}
        for y in range(top_y, base_y + 1):
            t = (y - top_y) / max(1, h)
            # Smooth woody taper + flared root buttress at bottom 30%
            flare = (max(0.0, (t - 0.65) / 0.35) ** 1.7) * 2.2
            hw = w_top + (w_base - w_top) * (t ** 0.8) + flare
            # Uneven organic wobble
            if y < top_y + 3:
                hw *= (0.68 + 0.16 * (y - top_y))
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            bounds[y] = (xl, xr)

        # Fill main volume & outline
        for y in range(top_y, base_y + 1):
            xl, xr = bounds[y]
            t = (y - top_y) / max(1, h)
            span = max(1, xr - xl)
            for x in range(xl, xr + 1):
                rel = (x - xl) / span
                # Uneven rounded top bumps check
                bump_shift = 0
                for bx, b_dy in tip_bumps:
                    if abs(x - (cx + bx)) <= 1:
                        bump_shift = b_dy

                eff_top = top_y + bump_shift
                if y < eff_top:
                    continue

                is_outline = (x == xl or x == xr or y == eff_top)
                if is_outline and y < base_y - 1:
                    put(img, x, y, wood[0])
                    continue

                # Top plane of blunt uneven rounded tip (3/4 view clearly visible)
                if y <= top_y + crown_h:
                    ct = (y - eff_top) / max(1, crown_h)
                    # Elliptical top cap highlight shifted top-left
                    dist_tl = math.hypot((x - (cx - 1.2)) / max(1.5, w_top), (y - (top_y + crown_h * 0.42)) / max(1.5, crown_h * 0.55))
                    if dist_tl < 0.55:
                        c = cedar[6]
                    elif dist_tl < 0.95:
                        c = cha[6]
                    elif rel < 0.72 and ct < 0.85:
                        c = cha[5]
                    else:
                        c = cha[4] if rel < 0.85 else cha[3]
                    put(img, x, y, c)
                else:
                    # Front cinnamon woody face with deep vertical flutes
                    # Base cylinder shading (top-left light -> right/bottom shadow)
                    if rel < 0.22:
                        base_idx = 5
                    elif rel < 0.50:
                        base_idx = 5 if t < 0.65 else 4
                    elif rel < 0.76:
                        base_idx = 4 if t < 0.5 else 3
                    else:
                        base_idx = 2

                    # Apply vertical fluted ridges & grooves
                    flute_mod = 0
                    for fx_off in flutes:
                        # Flutes fan slightly outward toward base
                        fx = cx + fx_off * (0.75 + 0.45 * t)
                        df = x - fx
                        if -0.65 <= df <= 0.45:
                            flute_mod = -2  # deep cinnamon-brown groove furrow
                        elif -1.55 <= df < -0.65:
                            flute_mod = +1  # sunlit ridge crest to left of groove

                    # Cinnamon warmth blend (cha + floorwood richness)
                    idx = max(1, min(6, base_idx + flute_mod))
                    if idx >= 5 and (x + y) % 3 == 0:
                        c = floorw[4]  # warm cinnamon highlight grain
                    elif idx == 4 and (y % 4 == 1):
                        c = floorw[3]  # warm cinnamon midtone
                    else:
                        c = cha[idx]

                    # Muddy moisture stain near bottom root transition
                    if y >= base_y - 2:
                        c = soil[2] if rel < 0.45 else (soil[1] if rel < 0.8 else wood[0])
                    put(img, x, y, c)

        # Re-enforce crisp dark woody top outline & uneven knobby cap rim creases
        for y in range(top_y - 1, top_y + 3):
            for x in range(cx - int(w_top) - 3, cx + int(w_top) + 4):
                if 0 <= x < 32 and 0 <= y < 32:
                    if img.getpixel((x, y))[3] == 255:
                        # If above pixel is transparent, outline with wood[0]
                        if y == 0 or img.getpixel((x, y - 1))[3] == 0:
                            put(img, x, y, wood[0])

        # Subtle growth-ring / weathered burl pit on the visible 3/4 top plane
        cap_y = top_y + max(2, crown_h // 2)
        put(img, cx, cap_y, cha[4])
        put(img, cx + 1, cap_y, cha[3])
        put(img, cx - 1, cap_y - 1, cedar[6])

        # Root buttress toes splaying out onto the muddy ridge (3/4 depth anchor)
        toe_offsets = [-int(w_base) - 1, -1, 2, int(w_base) + 1]
        for tx in toe_offsets:
            px = cx + tx
            put(img, px, base_y, cha[3] if tx < 0 else cha[2])
            put(img, px, base_y + 1, soil[2] if tx < 0 else soil[1])
            if tx in (-1, 2):
                put(img, px, base_y - 1, cha[4] if tx < 0 else cha[2])

    # Back-right medium blunt knee (drawn first)
    draw_knee(
        cx=24, top_y=8, base_y=24,
        w_top=2.4, w_base=3.8,
        flutes=[-1.6, 0.4, 2.0],
        tip_bumps=[(-2, 1), (0, 0), (2, 1)]
    )

    # Mid-left sturdy blunt knee
    draw_knee(
        cx=7, top_y=6, base_y=25,
        w_top=2.6, w_base=4.2,
        flutes=[-2.0, -0.2, 1.7],
        tip_bumps=[(-2, 0), (0, 1), (2, 0)]
    )

    # Center-front tall broad hero knee (uneven double-humped blunt tip, deep flutes)
    draw_knee(
        cx=15, top_y=2, base_y=27,
        w_top=3.2, w_base=5.2,
        flutes=[-2.8, -0.9, 1.0, 2.7],
        tip_bumps=[(-3, 1), (-1, 0), (1, 0), (2, 1), (3, 1)]
    )

    # Swamp moss tufts & wet mud clumps nestling in the root hollows between knees
    moss_spots = [
        (10, 23, moss[3]), (11, 23, moss[4]), (11, 24, moss[2]), (10, 24, moss[1]),
        (19, 24, moss[2]), (20, 23, moss[3]), (20, 24, moss[1]),
        (4, 25, moss[2]), (5, 25, moss[3])
    ]
    for mx, my, mc in moss_spots:
        put(img, mx, my, mc)

    # Crisp dark bottom outline along the muddy root ridge front edge
    for x in range(2, 30):
        for y in range(30, 22, -1):
            if img.getpixel((x, y))[3] == 255:
                put(img, x, y, soil[0])
                break

    return img


# ---------------------------------------------------------------------------
# 3. fa-wild-daffodil-bank (32x32)
# Three large yellow daffodils lean over upright blue-green blades, with one
# trumpet pointing sideways against the open sky.
# ---------------------------------------------------------------------------
def make_daffodil_bank():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    teal = PAL["teal"]
    midori = PAL["midori"]
    green = PAL["green"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    ora = PAL["orange"]
    straw = PAL["straw"]

    # 1. Earthy bank & soft contact shadow at bottom (3/4 ground anchor, leaves upper sky open)
    draw_ellipse_filled(img, 15, 29, 13.5, 2.2, soil[0])
    draw_ellipse_filled(img, 14.5, 28, 12.8, 2.3, soil[1])
    draw_ellipse_filled(img, 14, 27.2, 11.2, 1.8, soil[2])
    draw_ellipse_filled(img, 12.5, 26.7, 8.5, 1.2, soil[3])
    # Mossy bank rim details
    for px, py, pc in [
        (5, 27, midori[2]), (7, 27, soil[3]), (10, 28, midori[1]),
        (16, 28, soil[2]), (21, 28, midori[2]), (25, 28, soil[1])
    ]:
        put(img, px, py, pc)

    def draw_blade(x_base, y_base, height, lean_dx, width=2, front=False):
        """
        Draws an upright strap-like blue-green daffodil leaf blade with
        3/4 top-edge turnover highlight and dark teal/midori outline.
        """
        for i in range(height):
            t = i / max(1, height - 1)
            y = y_base - i
            # Gentle upright curve
            curve = (t ** 1.6) * lean_dx
            cx = int(round(x_base + curve))
            w = width if t < 0.78 else 1
            if i == height - 1:
                # Blunt-pointed blue-green blade tip
                put(img, cx, y, teal[0])
                if y + 1 <= y_base:
                    put(img, cx, y + 1, teal[4] if front else midori[5])
            else:
                if w == 1:
                    put(img, cx - 1, y, teal[0])
                    put(img, cx, y, teal[4] if front else midori[4])
                    put(img, cx + 1, y, midori[0])
                else:
                    # 4px total strap (outline, sunlit blue-green face, mid-tone, dark outline)
                    put(img, cx - 1, y, teal[0])
                    c_left = teal[4] if (front and t > 0.25) else (teal[3] if front else midori[4])
                    c_right = teal[2] if front else midori[3]
                    if t > 0.65 and front:
                        c_left = teal[5]  # top-plane arch catching sky light
                    put(img, cx, y, c_left)
                    put(img, cx + 1, y, c_right)
                    put(img, cx + 2, y, midori[0])

    # Back layer of upright blue-green blades
    back_blades = [
        (4, 28, 15, -2.0, 2, False),
        (7, 28, 18, -1.2, 2, False),
        (10, 27, 19, 0.5, 2, False),
        (13, 27, 17, -1.0, 2, False),
        (16, 28, 18, 1.5, 2, False),
        (19, 28, 16, 2.2, 2, False),
        (22, 28, 14, 3.0, 1, False),
    ]
    for b in back_blades:
        draw_blade(*b)

    # Three leaning green/blue-green flower stems rising from bank and arching right/forward
    def draw_stem(pts):
        for sx, sy in pts:
            put(img, sx - 1, sy, fol[0])
            put(img, sx, sy, green[3])
            put(img, sx + 1, sy, midori[1])

    # Stem 1: tall top-center-right flower (trumpet pointing sideways right against open sky!)
    stem1 = [(14, 27 - i) for i in range(10)] + [
        (15, 17), (15, 16), (16, 15), (16, 14), (17, 13), (18, 12), (19, 11), (20, 10), (21, 9)
    ]
    # Stem 2: upper-left large bloom leaning forward-right
    stem2 = [(9, 27 - i) for i in range(8)] + [
        (9, 19), (9, 18), (8, 17), (8, 16), (8, 15), (8, 14), (8, 13)
    ]
    # Stem 3: lower-center-right bloom leaning over blades
    stem3 = [(17, 28 - i) for i in range(6)] + [
        (18, 22), (18, 21), (19, 20), (19, 19), (20, 18)
    ]
    draw_stem(stem2)
    draw_stem(stem1)
    draw_stem(stem3)

    # Mid-foreground upright blue-green blades overlapping lower stems
    front_blades = [
        (5, 29, 14, -2.5, 2, True),
        (8, 29, 13, -0.5, 2, True),
        (12, 29, 15, 0.8, 2, True),
        (15, 29, 13, 1.8, 2, True),
        (21, 29, 11, 2.5, 2, True),
        (24, 28, 10, 2.8, 1, True),
    ]
    for b in front_blades:
        draw_blade(*b)

    def outline_yellow_region(points_set):
        """Adds crisp yellow[0] outline around a set of flower pixels without overwriting interior."""
        for (px, py) in list(points_set):
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if (nx, ny) not in points_set and 0 <= nx < 32 and 0 <= ny < 32:
                    put(img, nx, ny, yel[0])

    # -----------------------------------------------------------------------
    # Flower A (Top-Right, cx=22, cy=8):
    # Large yellow daffodil with its trumpet pointing SIDEWAYS (to the right,
    # x=24..30, y=5..11) cleanly silhouetted against the open transparent sky!
    # -----------------------------------------------------------------------
    fl_a_pixels = {}
    # papery brownish spathe bract behind calyx tube
    put(img, 19, 9, straw[1])
    put(img, 20, 9, straw[3])
    put(img, 20, 8, green[2])
    put(img, 21, 8, green[3])
    put(img, 21, 9, green[1])

    # 6 large yellow perianth petals flared vertically/diagonally in 3/4 side-profile plane
    petals_a = [
        # Upper-back & top sunlit petals (3/4 top visibility)
        [(21, 3), (22, 2), (23, 2), (21, 4), (22, 3), (23, 3), (24, 3), (22, 4), (23, 4), (24, 4), (22, 5), (23, 5)],
        # Upper-left sweeping petal
        [(18, 4), (19, 4), (20, 4), (19, 5), (20, 5), (21, 5), (20, 6), (21, 6)],
        # Mid-left rear petal
        [(18, 7), (19, 7), (20, 7), (19, 8), (20, 8), (21, 7)],
        # Lower-left drooping petal
        [(19, 10), (20, 10), (21, 10), (19, 11), (20, 11), (21, 11), (20, 12)],
        # Bottom large front petal
        [(22, 10), (23, 10), (22, 11), (23, 11), (24, 11), (22, 12), (23, 12), (24, 12), (23, 13)],
        # Upper-front overlapping petal
        [(24, 5), (25, 4), (25, 5), (24, 6), (25, 6)]
    ]
    for p_idx, plist in enumerate(petals_a):
        for (px, py) in plist:
            # Top-left lit yellow shading
            if py <= 4:
                c = yel[5] if px <= 23 else yel[4]
            elif py <= 7:
                c = yel[5] if px <= 20 else yel[4]
            elif py <= 10:
                c = yel[4] if px <= 22 else yel[3]
            else:
                c = yel[3] if px <= 22 else yel[2]
            fl_a_pixels[(px, py)] = c

    # Sideways-pointing golden-orange/yellow trumpet projecting right into open sky (x=23..30, y=6..10)
    # Cylindrical cone expanding toward ruffled mouth at x=29..30
    trumpet_a = {
        # Top sunlit rim of sideways trumpet (3/4 top cylinder surface)
        (23, 6): yel[5], (24, 6): yel[5], (25, 6): yel[5], (26, 6): yel[4], (27, 5): yel[5], (28, 5): ora[5], (29, 5): ora[5],
        # Upper-mid cylinder body
        (23, 7): yel[4], (24, 7): ora[5], (25, 7): ora[5], (26, 7): ora[4], (27, 6): ora[5], (28, 6): ora[4],
        # Mid cylinder core
        (23, 8): ora[4], (24, 8): ora[4], (25, 8): ora[4], (26, 8): ora[3], (27, 7): ora[4], (27, 8): ora[3],
        # Shaded underside of sideways trumpet
        (24, 9): ora[3], (25, 9): ora[2], (26, 9): ora[2], (27, 9): ora[2], (28, 9): ora[2], (29, 9): ora[3],
        (27, 10): ora[1], (28, 10): ora[2],
        # Flared ruffled trumpet mouth opening sideways at x=28..30 (3/4 glimpse inside opening)
        (28, 7): ora[2], (28, 8): ora[2],
        (29, 6): ora[4], (29, 7): ora[1], (29, 8): ora[2],
        (30, 6): ora[5], (30, 7): yel[5], (30, 8): ora[4], (30, 9): ora[3],  # frilled rim + stamen highlight!
    }
    for k, v in trumpet_a.items():
        fl_a_pixels[k] = v

    outline_yellow_region(set(fl_a_pixels.keys()))
    for (px, py), c in fl_a_pixels.items():
        put(img, px, py, c)
    # Extra crisp separation crease where trumpet emerges from petals
    put(img, 23, 9, ora[1])
    put(img, 22, 8, yel[2])

    # -----------------------------------------------------------------------
    # Flower B (Upper-Left, cx=8, cy=10):
    # Large 3/4 top-down bloom leaning forward-right over the blades
    # -----------------------------------------------------------------------
    fl_b_pixels = {}
    # Star-like 6 broad yellow tepals seen in 3/4 perspective (wider than tall)
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            px, py = 8 + dx, 10 + dy
            # 6-lobed daffodil star equation in 3/4 foreshortened aspect
            ang = math.atan2(dy * 1.22, dx)
            r = math.hypot(dx, dy * 1.22)
            lobe = 3.6 + 2.2 * abs(math.cos(3.0 * (ang - 0.25)))
            if r <= lobe:
                # Top-left bright petals, bottom-right shaded petals, petal midrib texture
                if dy <= -2 and dx <= 2:
                    c = yel[5]
                elif dx <= -2 and dy <= 1:
                    c = yel[5]
                elif dy <= 1 and dx <= 3:
                    c = yel[4]
                elif dy <= 3:
                    c = yel[3]
                else:
                    c = yel[2]
                # Subtle petal overlap creases
                if (dx == 0 and dy < -1) or (dy == 0 and dx < -2):
                    c = yel[4]
                fl_b_pixels[(px, py)] = c

    outline_yellow_region(set(fl_b_pixels.keys()))
    for (px, py), c in fl_b_pixels.items():
        put(img, px, py, c)

    # Prominent 3/4 central golden-orange trumpet cup leaning down-right (center around 9, 11)
    cup_b = [
        # Outer dark rim shadow under cup
        (7, 12, ora[1]), (8, 13, ora[1]), (9, 13, ora[0]), (10, 13, ora[0]), (11, 12, ora[0]), (12, 11, ora[1]),
        # Cup cylinder wall (3/4 depth)
        (7, 10, ora[4]), (7, 11, ora[3]), (8, 12, ora[3]), (9, 12, ora[2]), (10, 12, ora[2]), (11, 11, ora[2]),
        # Ruffled bright trumpet crown rim & deep center throat with pale stamen dot
        (8, 9, yel[5]), (9, 9, ora[5]), (10, 9, ora[5]), (11, 9, ora[4]),
        (8, 10, ora[5]), (9, 10, ora[2]), (10, 10, ora[1]), (11, 10, ora[4]),
        (8, 11, ora[4]), (9, 11, yel[5]), (10, 11, ora[2]), (12, 10, ora[3]),
    ]
    for px, py, c in cup_b:
        put(img, px, py, c)

    # -----------------------------------------------------------------------
    # Flower C (Lower-Right-Center, cx=20, cy=18):
    # Third large yellow daffodil leaning forward over the upright blue-green blades
    # -----------------------------------------------------------------------
    fl_c_pixels = {}
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            px, py = 20 + dx, 18 + dy
            ang = math.atan2(dy * 1.25, dx)
            r = math.hypot(dx, dy * 1.25)
            lobe = 3.5 + 2.1 * abs(math.cos(3.0 * (ang + 0.35)))
            if r <= lobe:
                if dy <= -2 and dx <= 2:
                    c = yel[5]
                elif dx <= -1 and dy <= 1:
                    c = yel[4] if dy > -1 else yel[5]
                elif dy <= 2 and dx <= 3:
                    c = yel[4] if (dx + dy) < 2 else yel[3]
                else:
                    c = yel[2]
                fl_c_pixels[(px, py)] = c

    outline_yellow_region(set(fl_c_pixels.keys()))
    for (px, py), c in fl_c_pixels.items():
        put(img, px, py, c)

    # 3/4 forward-tilted trumpet on Flower C (tilted slightly down-left/forward)
    cup_c = [
        (17, 19, ora[1]), (18, 20, ora[1]), (19, 21, ora[0]), (20, 21, ora[0]), (21, 20, ora[0]), (22, 19, ora[1]),
        (18, 18, ora[4]), (18, 19, ora[3]), (19, 20, ora[3]), (20, 20, ora[2]), (21, 19, ora[2]),
        (18, 17, yel[5]), (19, 17, ora[5]), (20, 17, ora[5]), (21, 17, ora[4]),
        (19, 18, ora[2]), (20, 18, ora[1]), (21, 18, ora[4]),
        (19, 19, ora[4]), (20, 19, yel[5]),
    ]
    for px, py, c in cup_c:
        put(img, px, py, c)

    # One crisp foreground blue-green blade tip peeking up at bottom-left & bottom-right
    # so the daffodils visibly lean *over* the upright blue-green blades
    draw_blade(3, 28, 11, -1.5, 1, True)
    draw_blade(26, 28, 8, 1.8, 1, True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-bamboo-shoots", 32, 16, make_bamboo_shoots()),
        ("fa-cypress-knees", 32, 32, make_cypress_knees()),
        ("fa-wild-daffodil-bank", 32, 32, make_daffodil_bank()),
    ]

    for sprite_id, w, h, img in sprites:
        verify_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()