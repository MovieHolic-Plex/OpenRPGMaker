import sys
import os
import math
import random
from pathlib import Path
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def fill_ellipse_exact(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def outline_region(img, mask_fn, outline_col):
    w, h = img.size
    to_outline = []
    for y in range(h):
        for x in range(w):
            if mask_fn(x, y):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < w and 0 <= ny < h) or not mask_fn(nx, ny):
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        put_px(img, x, y, outline_col)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r,g,b)} at ({x},{y})")


# -----------------------------------------------------------------------------
# SPRITE 1: fa-peapod-settee (48x32)
# Split green pea pod curling up at both ends around 3 round pea cushions,
# resting on a pair of blunt twig feet, strict 3/4 top-down view.
# -----------------------------------------------------------------------------
def draw_peapod_settee():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    grn = PAL["green"]
    mos = PAL["moss"]
    wd = PAL["wood"]
    shd = PAL["pavement"]

    # 1. Soft opaque contact shadow on the ground (y=26..30)
    fill_ellipse_exact(img, 23.5, 28.0, 19.5, 2.6, shd[1])
    fill_ellipse_exact(img, 23.5, 28.0, 15.5, 1.8, shd[0])
    # Shadow bulges under the two twig feet
    fill_ellipse_exact(img, 13.0, 29.2, 4.2, 1.5, shd[0])
    fill_ellipse_exact(img, 34.0, 29.2, 4.2, 1.5, shd[0])

    # 2. Blunt twig feet (front-left around x=10..16, front-right around x=31..37)
    def draw_twig_foot(x0, y0, flip=False):
        # Short angled gnarly twig cylinder protruding forward-outward
        pts = []
        for y in range(y0, y0 + 6):
            dy = y - y0
            shift = (-1 if not flip else 1) * (dy // 2)
            for dx in range(-3, 4):
                x = x0 + dx + shift
                pts.append((x, y, dx, dy))
        foot_set = {(x, y) for (x, y, _, _) in pts}
        for x, y, dx, dy in pts:
            is_edge = any((nx, ny) not in foot_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge:
                put_px(img, x, y, wd[0])
            else:
                if dy == 1:
                    col = wd[2]
                elif dx < 0:
                    col = wd[5] if dy < 4 else wd[4]
                elif dx == 0:
                    col = wd[4]
                else:
                    col = wd[2] if dx > 1 else wd[3]
                put_px(img, x, y, col)
        # Blunt cut wood grain end face at bottom-front
        end_cx = x0 + (-2 if not flip else 2)
        end_cy = y0 + 4
        for ey in range(end_cy - 1, end_cy + 2):
            for ex in range(end_cx - 2, end_cx + 3):
                if abs(ex - end_cx) + abs(ey - end_cy) <= 2:
                    put_px(img, ex, ey, wd[5] if (ex + ey) % 2 == 0 else wd[6])
        put_px(img, end_cx, end_cy, wd[3])  # pith dot
        # Re-outline outer bottom edge
        for ex in range(end_cx - 2, end_cx + 3):
            if (ex, end_cy + 2) not in foot_set and get_px(img, ex, end_cy + 1)[3] == 255:
                put_px(img, ex, end_cy + 2, wd[0])

    draw_twig_foot(13, 24, flip=False)
    draw_twig_foot(34, 24, flip=True)

    # 3. Back half of the split pea pod (curving up as backrest + curled tips)
    # Center x = 23.5. Width spans x = 2..45.
    pod_pixels = {}

    # Define smooth pod geometry:
    # Back shell upper rim y_back_top(x), inner hollow floor, front lip y_front_top(x), lower hull bottom y_bot(x)
    for x in range(2, 46):
        nx = (x - 23.5) / 20.5  # -1.05 .. +1.05
        ax = abs(nx)

        # Back rim arches down slightly in middle, curls sharply up at ends
        if ax <= 1.0:
            back_top = int(round(8.2 - 3.8 * (nx ** 2) - 2.8 * (nx ** 6)))
            bot = int(round(25.8 - 4.2 * (nx ** 2) - 6.5 * (nx ** 6)))
        else:
            # Extreme curled tips
            back_top = int(round(3.0 + (ax - 1.0) * 10))
            bot = int(round(13.5 - (ax - 1.0) * 14))

        if bot >= back_top:
            for y in range(back_top, bot + 1):
                pod_pixels[(x, y)] = "hull"

    # Add tightly curled pod tendrils/tips at left (x=1..7, y=3..11) and right (x=40..46, y=3..11)
    # Left inward curl & calyx cap
    curl_left = [
        (3, 5), (4, 4), (5, 4), (6, 4), (7, 5), (7, 6), (6, 7),
        (2, 6), (2, 7), (2, 8), (3, 6), (3, 7), (3, 8), (3, 9),
        (4, 5), (4, 6), (4, 7), (5, 5), (5, 6),
        (1, 5), (2, 4), (2, 5)  # little stem tip
    ]
    for cx, cy in curl_left:
        pod_pixels[(cx, cy)] = "curl_l"

    # Right upward tapered pod point curl
    curl_right = [
        (43, 4), (42, 4), (41, 4), (40, 5), (40, 6), (41, 7),
        (44, 5), (44, 6), (44, 7), (44, 8), (43, 5), (43, 6), (43, 7), (43, 8),
        (42, 5), (42, 6), (45, 5), (45, 6), (45, 4), (46, 3), (45, 3)
    ]
    for cx, cy in curl_right:
        pod_pixels[(cx, cy)] = "curl_r"

    # Paint pod base hull + interior cavity (3/4 view clearly shows interior hollow + upper wall)
    for (x, y), kind in pod_pixels.items():
        nx = (x - 23.5) / 20.5
        ax = abs(nx)
        # Neighbor check for outline
        is_edge = any((nxp, nyp) not in pod_pixels for nxp, nyp in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, fol[0])
            continue

        # Determine front lip curve (separating interior hollow / top rim from front exterior hull)
        front_lip_y = 18.8 - 2.6 * (nx ** 2) - 4.2 * (nx ** 4)
        back_top_y = 8.2 - 3.8 * (nx ** 2) - 2.8 * (nx ** 6)
        bot_y = 25.8 - 4.2 * (nx ** 2) - 6.5 * (nx ** 6)

        if ax > 0.86 or kind in ("curl_l", "curl_r"):
            # Curled pod ends: bright top-left highlight, shaded inner/right
            if y < 7 and x < 24:
                col = fol[6] if y <= 5 else fol[5]
            elif y < 7 and x >= 24:
                col = fol[5] if x < 44 else fol[4]
            elif x < 8:
                col = fol[5] if x <= 4 else fol[4]
            else:
                col = fol[3] if x >= 43 else fol[4]
            put_px(img, x, y, col)
        elif y <= back_top_y + 2.0:
            # Top ridge of back pod wall (lit from top-left)
            col = fol[6] if nx < 0.2 else fol[5]
            put_px(img, x, y, col)
        elif y < front_lip_y - 1.2:
            # Interior lining of the split pod (pithy pale-moss / soft green inner concavity)
            depth_t = (y - (back_top_y + 2.0)) / max(1.0, (front_lip_y - back_top_y - 3.0))
            if depth_t < 0.35:
                col = mos[4] if nx < 0.3 else mos[3]
            elif depth_t < 0.7:
                col = mos[3] if nx < 0.2 else mos[2]
            else:
                col = fol[2]  # deep crease behind/under cushions
            put_px(img, x, y, col)
        elif y <= front_lip_y + 0.8:
            # Front split rim / seam lip of the lower shell (crisp highlight)
            if y < front_lip_y - 0.2:
                col = fol[1]  # inner shadow line right behind front lip
            else:
                col = fol[6] if nx < 0.15 else (fol[5] if nx < 0.6 else fol[4])
            put_px(img, x, y, col)
        else:
            # Front/lower exterior shell belly (rounded 3D cylinder shaded top-left to bottom-right)
            hull_t = (y - front_lip_y) / max(1.0, (bot_y - front_lip_y))
            light_bias = -0.18 * nx  # left side slightly brighter, right side darker
            val = hull_t - light_bias
            if val < 0.28:
                col = fol[5]
            elif val < 0.58:
                col = fol[4]
            elif val < 0.82:
                col = fol[3]
            else:
                col = fol[2] if nx < 0.2 else fol[1]
            put_px(img, x, y, col)

    # Add subtle diagonal pod vein ribs on lower front shell
    for vx in (12, 18, 24, 30, 35):
        for dy in range(3):
            px_x = vx + (dy // 2)
            px_y = 21 + dy
            cur = get_px(img, px_x, px_y)
            if cur in (fol[4], fol[3]):
                put_px(img, px_x, px_y, fol[5] if cur == fol[4] else fol[4])

    # Small calyx star / stem cap on the left curled end
    put_px(img, 1, 5, mos[1])
    put_px(img, 2, 4, mos[2])
    put_px(img, 2, 5, mos[4])
    put_px(img, 3, 5, mos[3])

    # 4. Three plump round pea cushions nestled inside the split pod!
    # Drawn before re-asserting the front shell overlap lip so they sit *inside* the pod.
    pea_specs = [
        (14.0, 14.2, 5.2, 4.6),  # Left pea cushion
        (23.5, 14.8, 5.5, 4.8),  # Center pea cushion
        (33.0, 14.2, 5.2, 4.6),  # Right pea cushion
    ]

    # Draw outer cushions first, center cushion slightly overlapping or side-by-side snugly
    for idx in (0, 2, 1):
        cx, cy, rx, ry = pea_specs[idx]
        pea_set = set()
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    pea_set.add((x, y))

        for (x, y) in pea_set:
            is_edge = any((nxp, nyp) not in pea_set for nxp, nyp in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge:
                # Soft dark green seam between peas, darker at bottom
                put_px(img, x, y, grn[0] if y > cy else grn[1])
            else:
                # Spherical shading with top-left light source
                lx = (x - (cx - rx * 0.35)) / rx
                ly = (y - (cy - ry * 0.38)) / ry
                dist = math.sqrt(lx * lx + ly * ly)
                if dist < 0.35:
                    col = grn[5]  # glossy/plump highlight
                elif dist < 0.78:
                    col = grn[4]
                elif dist < 1.18:
                    col = grn[3]
                elif dist < 1.50:
                    col = grn[2]
                else:
                    col = grn[1]
                put_px(img, x, y, col)

        # Tiny cushion dimple / hilum detail on top-front of each pea cushion
        hx, hy = int(round(cx - 1)), int(round(cy - 2))
        put_px(img, hx, hy, grn[5])
        put_px(img, hx + 1, hy, grn[5])

    # 5. Re-draw the front lower pod lip overlapping the bottom of the 3 pea cushions
    for x in range(6, 42):
        nx = (x - 23.5) / 20.5
        front_lip_y = int(round(18.2 - 2.8 * (nx ** 2) - 3.6 * (nx ** 4)))
        # Dark tuck shadow where peas meet the front pod rim
        put_px(img, x, front_lip_y - 1, fol[0] if abs(nx) < 0.78 else fol[1])
        # Crisp illuminated top edge of the lower pod wall
        lip_col = fol[6] if nx < 0.15 else (fol[5] if nx < 0.58 else fol[4])
        put_px(img, x, front_lip_y, lip_col)
        # Blend 1px below lip into upper hull
        below_col = fol[5] if nx < 0.0 else (fol[4] if nx < 0.5 else fol[3])
        put_px(img, x, front_lip_y + 1, below_col)

    # Ensure outer silhouette along bottom and curled tips has clean foliage[0] outline
    for x in range(1, 47):
        for y in range(2, 27):
            if (x, y) in pod_pixels:
                if any((nxp, nyp) not in pod_pixels and get_px(img, nxp, nyp)[3] == 0
                       for nxp, nyp in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                    put_px(img, x, y, fol[0])

    return img


# -----------------------------------------------------------------------------
# SPRITE 2: fa-thimble-stove (32x32)
# Overturned copper thimble forming a squat stove, bent stovepipe on the
# dimpled crown, and two glowing twig ends in the front opening.
# -----------------------------------------------------------------------------
def draw_thimble_stove():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["aka"]       # Rich 8-shade copper ramp (#2b1430 -> #f0cc9c)
    iron = PAL["ibushi"]   # Sooty dark stovepipe metal (#1f1c2e -> #dcd9cc)
    wd = PAL["darkwood"]   # Charred twig ends
    org = PAL["orange"]    # Ember glow
    yel = PAL["yellow"]    # Hot core glow
    shd = PAL["pavement"]  # Ground contact shadow

    # 1. Ground contact shadow (opaque dark pavement shades)
    fill_ellipse_exact(img, 15.5, 27.5, 12.2, 3.2, shd[1])
    fill_ellipse_exact(img, 15.5, 27.2, 10.5, 2.4, shd[0])
    # Warm firelight spill on ground directly in front of stove mouth (still palette locked)
    fill_ellipse_exact(img, 15.0, 29.0, 4.5, 1.2, cop[1])

    # 2. Overturned copper thimble body (squat tapered frustum + flared bottom rim)
    # Top crown ellipse centered at (15.5, 11.5), rx=8.2, ry=3.5 (clearly visible 3/4 top plane!)
    # Base flared collar centered at (15.5, 25.5), rx=11.0, ry=3.5
    thimble_set = set()

    # Build frustum walls from y=11 to y=26
    for y in range(8, 30):
        for x in range(3, 29):
            # Top crown ellipse
            dx_top = (x - 15.5) / 8.3
            dy_top = (y - 11.5) / 3.6
            in_top = (dx_top * dx_top + dy_top * dy_top <= 1.0)

            # Bottom flared collar lip (y around 24.5..28.5)
            dx_rim = (x - 15.5) / 11.2
            dy_rim = (y - 25.4) / 3.7
            in_rim = (dx_rim * dx_rim + dy_rim * dy_rim <= 1.0)

            # Main tapered body between y=11.5 and y=25.2
            in_frustum = False
            if 11 <= y <= 26:
                t = max(0.0, min(1.0, (y - 11.5) / 13.7))
                rx_y = 8.3 + t * 2.1  # widens from 8.3 to 10.4 before rim flare
                ry_front = 3.2 + t * 0.4
                # Include pixels within horizontal span + curved bottom arc at each slice
                if abs(x - 15.5) <= rx_y:
                    in_frustum = True

            if in_top or in_rim or in_frustum:
                # Trim bottom contour cleanly along the rim ellipse
                max_y_at_x = 25.4 + 3.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.2) ** 2))
                min_y_at_x = 11.5 - 3.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.3) ** 2)) if abs(x - 15.5) <= 8.3 else 11.5 + (abs(x - 15.5) - 8.3) * 4.5
                if min_y_at_x - 0.3 <= y <= max_y_at_x + 0.2:
                    thimble_set.add((x, y))

    # Shade thimble copper body
    for (x, y) in thimble_set:
        is_edge = any((nx, ny) not in thimble_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, cop[0])
            continue

        # Check if on the 3/4 top crown plane
        dx_top = (x - 15.5) / 7.8
        dy_top = (y - 11.5) / 3.1
        on_crown = (dx_top * dx_top + dy_top * dy_top <= 1.0)

        # Check if on the bottom rolled bead / collar rim of the overturned thimble
        rim_curve_y = 23.4 + 2.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.6) ** 2))
        on_collar = (y >= rim_curve_y)

        nx = (x - 15.5) / 10.5  # -1 (left) to +1 (right)

        if on_crown:
            # Flat/slightly domed dimpled crown lit from top-left
            light = -0.5 * dx_top - 0.5 * dy_top
            if light > 0.25:
                col = cop[6]
            elif light > -0.15:
                col = cop[5]
            else:
                col = cop[4]
            put_px(img, x, y, col)
        elif on_collar:
            # Rolled copper lip around the base (smooth band, bright specular on left)
            is_collar_top = (y < rim_curve_y + 1.1)
            if is_collar_top:
                col = cop[7] if -0.65 < nx < -0.15 else (cop[6] if nx < 0.25 else cop[4])
            else:
                if nx < -0.55:
                    col = cop[4]
                elif nx < -0.15:
                    col = cop[6]
                elif nx < 0.25:
                    col = cop[5]
                elif nx < 0.6:
                    col = cop[3]
                else:
                    col = cop[2]
            put_px(img, x, y, col)
        else:
            # Cylindrical tapered copper wall with strong vertical metallic sheen on left-front
            if nx < -0.72:
                col = cop[3]
            elif nx < -0.45:
                col = cop[6]
            elif nx < -0.22:
                col = cop[7]  # specular copper reflection stripe
            elif nx < 0.08:
                col = cop[5]
            elif nx < 0.42:
                col = cop[4]
            elif nx < 0.72:
                col = cop[3]
            else:
                col = cop[2]

            # Highlight ridge along front edge of the crown
            crown_front_y = 11.5 + 3.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.0) ** 2))
            if abs(x - 15.5) <= 7.6 and abs(y - crown_front_y) < 0.7:
                col = cop[7] if nx < 0.1 else cop[5]

            put_px(img, x, y, col)

    # 3. Signature thimble dimples!
    # Crown dimples on the top plane
    crown_dimples = [(11, 11), (13, 10), (13, 12), (15, 13), (18, 12), (20, 11)]
    for dx, dy in crown_dimples:
        put_px(img, dx, dy, cop[2])
        if get_px(img, dx + 1, dy) != cop[0]:
            put_px(img, dx + 1, dy, cop[6])

    # Staggered waffle dimple pattern across the front/sides of the copper wall
    for row_idx, base_y in enumerate((15, 17, 19, 21)):
        offset = 1 if row_idx % 2 == 1 else 0
        for bx in range(8 + offset, 24, 3):
            nx = (bx - 15.5) / 9.8
            if abs(nx) > 0.85:
                continue
            curve_y = int(round(base_y + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx)) - 1.2))
            # Skip area where the arched front stove firebox opening will be carved
            if 11 <= bx <= 19 and curve_y >= 19:
                continue
            # Dimple pit (top-left shadow inside pit, bottom-right catchlight)
            pit_dark = cop[3] if nx < -0.15 else (cop[2] if nx < 0.35 else cop[1])
            pit_lit = cop[7] if nx < 0.0 else (cop[5] if nx < 0.45 else cop[3])
            put_px(img, bx, curve_y, pit_dark)
            if get_px(img, bx, curve_y + 1)[3] == 255 and get_px(img, bx, curve_y + 1) != cop[0]:
                put_px(img, bx, curve_y + 1, pit_lit)

    # 4. Arched front stove opening cut out of the thimble rim (centered at x=15, y=20..28)
    opening_set = set()
    for y in range(19, 29):
        for x in range(11, 20):
            # Arch top around y=19.5, sides x=11..19 down to base
            dx = (x - 15.0) / 4.2
            if y < 23:
                dy = (y - 23.0) / 4.0
                if dx * dx + dy * dy <= 1.0:
                    opening_set.add((x, y))
            else:
                if abs(dx) <= 1.0 and (x, y) in thimble_set:
                    opening_set.add((x, y))

    # Copper arch trim lip around opening + deep fiery interior
    for (x, y) in opening_set:
        # Frame arch with dark copper outline & warm reflected copper inner edge
        is_arch_border = any((nx, ny) not in opening_set and (nx, ny) in thimble_set
                             for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)))
        if is_arch_border:
            put_px(img, x, y, cop[0] if y < 21 else cop[1])
        else:
            # Firebox interior back wall (glowing deep orange-red to dark soot at top)
            if y <= 21:
                put_px(img, x, y, org[0])
            elif y <= 23:
                put_px(img, x, y, org[1])
            elif y <= 25:
                put_px(img, x, y, org[2])
            else:
                put_px(img, x, y, wd[1])  # hearth floor inside opening

    # Highlight the cut copper rim around the stove arch catching firelight
    for y in range(19, 28):
        for x in (10, 20):
            if (x, y) in thimble_set and get_px(img, x, y) != cop[0]:
                put_px(img, x, y, cop[6] if x == 10 else cop[5])
    for x in range(12, 19):
        put_px(img, x, 18, cop[6] if x < 16 else cop[5])

    # 5. Two glowing twig ends sticking slightly out of the front opening!
    # Twig 1 (left-front, angled slightly forward-left: from inside (14,24) out to (11,28))
    twig1 = [
        (14, 24), (13, 24), (14, 25), (13, 25), (12, 25),
        (13, 26), (12, 26), (11, 26), (12, 27), (11, 27), (10, 27), (11, 28)
    ]
    # Twig 2 (right-front, angled slightly forward-right: from inside (16,24) out to (19,28))
    twig2 = [
        (16, 24), (17, 24), (16, 25), (17, 25), (18, 25),
        (17, 26), (18, 26), (19, 26), (18, 27), (19, 27), (18, 28)
    ]

    for tx, ty in twig1:
        # Glowing hot coal tip inside opening, charred darkwood bark outside
        if ty <= 24:
            put_px(img, tx, ty, yel[5] if tx == 14 else yel[4])
        elif ty == 25:
            put_px(img, tx, ty, org[4] if tx >= 13 else org[3])
        elif ty == 26:
            put_px(img, tx, ty, org[2] if tx == 13 else wd[3])
        else:
            put_px(img, tx, ty, wd[4] if tx == 11 and ty == 27 else wd[1])
    # Outline protruding tip of twig 1 with darkwood[0]
    for ox, oy in ((10, 26), (9, 27), (10, 28), (11, 29), (12, 28)):
        put_px(img, ox, oy, wd[0])
    # Glowing ember crack on front cut of twig 1
    put_px(img, 11, 27, org[4])
    put_px(img, 12, 26, yel[4])

    for tx, ty in twig2:
        if ty <= 24:
            put_px(img, tx, ty, yel[5] if tx == 16 else org[5])
        elif ty == 25:
            put_px(img, tx, ty, org[4] if tx <= 17 else org[2])
        elif ty == 26:
            put_px(img, tx, ty, org[2] if tx == 17 else wd[3])
        else:
            put_px(img, tx, ty, wd[3] if tx == 18 and ty == 27 else wd[1])
    for ox, oy in ((20, 26), (20, 27), (19, 28), (18, 29), (17, 28)):
        put_px(img, ox, oy, wd[0])
    # Glowing ember tip on twig 2
    put_px(img, 18, 27, org[4])
    put_px(img, 17, 26, yel[4])

    # Bright lick of flame / hot coal core deep between the two twigs
    put_px(img, 15, 24, yel[5])
    put_px(img, 15, 23, yel[4])
    put_px(img, 14, 23, org[4])
    put_px(img, 16, 23, org[4])
    put_px(img, 15, 22, org[3])
    put_px(img, 15, 25, org[4])

    # 6. Bent stovepipe mounted on the dimpled crown!
    # Collar flange seated at (16, 10), vertical riser up to y=5, 90-deg elbow bending right to x=25, y=3..7
    # Copper/iron mounting collar ring on crown
    for x in range(14, 20):
        put_px(img, x, 11, iron[0])
    for x in range(14, 20):
        put_px(img, x, 10, iron[3] if x < 17 else iron[1])

    pipe_set = set()
    # Vertical pipe segment: x=14..19, y=4..10
    for y in range(4, 11):
        for x in range(14, 20):
            pipe_set.add((x, y))
    # Elbow bend + horizontal pipe segment angling right & slightly up: x=15..26, y=2..7
    for y in range(2, 8):
        for x in range(15, 27):
            # Round off outer top-left elbow corner
            if x == 15 and y == 2:
                continue
            if x == 15 and y == 3:
                continue
            if x == 16 and y == 2:
                continue
            # Trim inner elbow crook cleanly
            if x >= 20 and y == 7:
                continue
            pipe_set.add((x, y))

    # Shade stovepipe with crisp metallic cylinder shading + crimped joint bands
    for (x, y) in pipe_set:
        is_edge = any((nx, ny) not in pipe_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, iron[0])
            continue

        if x >= 24:
            # Open oval mouth at right end of bent stovepipe (x=24..26, y=2..6)
            put_px(img, x, y, iron[1] if x == 25 else iron[4])
        elif y <= 6 and x >= 17:
            # Horizontal top section of bent pipe (lit from top)
            if y == 3:
                col = iron[6]
            elif y == 4:
                col = iron[5]
            elif y == 5:
                col = iron[3]
            else:
                col = iron[2]
            # Crimped elbow seam ring at x=20
            if x == 20:
                col = iron[6] if y <= 4 else iron[1]
            put_px(img, x, y, col)
        else:
            # Vertical lower riser section (lit from left)
            if x == 15:
                col = iron[6]
            elif x == 16:
                col = iron[5]
            elif x == 17:
                col = iron[3]
            else:
                col = iron[2]
            # Seam ring at y=8
            if y == 8:
                col = iron[6] if x <= 16 else iron[1]
            put_px(img, x, y, col)

    # Dark sooty opening inside the right stovepipe nozzle (3/4 view oval opening)
    put_px(img, 25, 3, iron[0])
    put_px(img, 25, 4, iron[1])
    put_px(img, 25, 5, iron[0])
    put_px(img, 24, 3, iron[5])
    put_px(img, 24, 4, iron[6])
    put_px(img, 24, 5, iron[4])

    return img


# -----------------------------------------------------------------------------
# SPRITE 3: fa-walnut-suitcase (32x16)
# Two ridged walnut halves clasping into a broad oval suitcase resting on its
# long edge, with a curved green stem handle above and a red latch in front.
# -----------------------------------------------------------------------------
def draw_walnut_suitcase():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    nut = PAL["cha"]       # Warm 8-shade walnut shell ramp (#24142a -> #e8c890)
    stm = PAL["foliage"]   # Green stem handle (#0e2024 -> #a4d468)
    red = PAL["red"]       # Red front latch (#3a1030 -> #ee9a6a)
    shd = PAL["pavement"]  # Ground contact shadow

    # 1. Opaque contact shadow beneath the broad oval walnut suitcase (y=13..15)
    fill_ellipse_exact(img, 15.5, 14.0, 12.8, 1.5, shd[1])
    fill_ellipse_exact(img, 15.5, 14.0, 10.2, 1.0, shd[0])

    # 2. Broad oval walnut shell body resting on its long edge (x=3..28, y=3..14)
    # 3/4 top-down view:
    # - Back walnut half + top split seam visible across the upper 35-40% plane (y=3..7)
    # - Front walnut half curving down across the front face (y=7..14)
    shell_set = set()
    cx, cy = 15.5, 8.7
    rx, ry = 12.6, 5.4

    for y in range(3, 15):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slightly pointed walnut ends (lemon-oval walnut silhouette)
            pinch = 1.0 - 0.14 * (dx * dx)
            if (dx * dx) + (dy / max(0.5, pinch)) ** 2 <= 1.0:
                shell_set.add((x, y))

    # Paint base 3D volume of the two clasped walnut halves
    for (x, y) in shell_set:
        is_edge = any((nx, ny) not in shell_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, nut[0])
            continue

        nx = (x - cx) / rx  # -1..+1

        # In 3/4 top-down view, the suitcase clasp seam runs horizontally in an arc
        # across the visible top-front plane: slightly higher in center-back or arching forward!
        # Since the suitcase stands upright on its long edge, the seam between the two halves
        # runs right along the top crest AND down the left/right ends, with the red latch clasping
        # over the seam on the front! Wait: "Two ridged walnut halves clasp into a broad oval suitcase
        # resting on its long edge, with a curved green stem handle above and a red latch in front."
        # Yes! Like a classic upright clamshell suitcase: a front walnut half and a back walnut half
        # meeting along a central perimeter seam visible across the 3/4 top plane (around y=6..7)
        # with the red latch clasping across the seam on the upper-front face!
        seam_y = 6.3 + 1.3 * math.sqrt(max(0.0, 1.0 - nx * nx))

        if abs(y - seam_y) < 0.55:
            # Raised walnut suture flange / clasp seam ridge between the back half and front half
            if nx < 0.25:
                col = nut[1]  # crisp seam groove
            else:
                col = nut[0]
            put_px(img, x, y, col)
        elif y < seam_y:
            # Top plane (back walnut half crown + back flange): brightly lit from top-left!
            if nx < -0.35:
                col = nut[6]
            elif nx < 0.25:
                col = nut[7] if y <= 5 else nut[6]
            elif nx < 0.65:
                col = nut[5]
            else:
                col = nut[4]
            # Bright raised lip just behind the clasp seam
            if seam_y - 1.4 <= y < seam_y - 0.55:
                col = nut[7] if nx < 0.35 else nut[5]
            put_px(img, x, y, col)
        else:
            # Front walnut half face (y from ~7.5 down to 13): rich rounded shell volume
            # Raised front flange rim right below seam_y
            if y < seam_y + 1.3:
                col = nut[7] if nx < 0.15 else (nut[6] if nx < 0.55 else nut[4])
            else:
                depth_t = (y - (seam_y + 1.0)) / max(1.0, (13.2 - seam_y))
                shade_bias = depth_t + 0.28 * max(0.0, nx) - 0.15 * max(0.0, -nx)
                if shade_bias < 0.25:
                    col = nut[6]
                elif shade_bias < 0.52:
                    col = nut[5]
                elif shade_bias < 0.78:
                    col = nut[4]
                else:
                    col = nut[3] if nx < 0.2 else nut[2]
            put_px(img, x, y, col)

    # 3. Distinct walnut shell ridges & pits (wrinkled woody convolutions on both halves)
    # Top plane ridges (back half)
    top_pits = [(9, 5), (12, 5), (19, 5), (22, 5), (10, 6), (21, 6)]
    for px_x, px_y in top_pits:
        if (px_x, px_y) in shell_set and get_px(img, px_x, px_y) != nut[0]:
            put_px(img, px_x, px_y, nut[3])
            if get_px(img, px_x - 1, px_y) != nut[0]:
                put_px(img, px_x - 1, px_y, nut[7])

    # Front walnut half sculpted longitudinal/vermicular ridges & dark crevices
    crevices = [
        (6, 9), (7, 9), (8, 10),
        (9, 8), (10, 9), (11, 10), (10, 11), (12, 11),
        (11, 8), (12, 9),
        (19, 9), (20, 8),
        (20, 10), (21, 9), (22, 10), (21, 11), (19, 11),
        (23, 9), (24, 9), (25, 10),
        (8, 12), (13, 12), (18, 12), (23, 12)
    ]
    highlights = [
        (7, 8), (8, 9), (10, 8), (11, 9), (9, 10),
        (19, 8), (20, 9), (22, 8), (23, 8), (12, 10)
    ]
    for cx_p, cy_p in crevices:
        if (cx_p, cy_p) in shell_set and get_px(img, cx_p, cy_p) != nut[0]:
            dark_c = nut[2] if cx_p < 16 else nut[1]
            put_px(img, cx_p, cy_p, dark_c)
    for hx_p, hy_p in highlights:
        if (hx_p, hy_p) in shell_set and get_px(img, hx_p, hy_p) != nut[0]:
            lit_c = nut[7] if hx_p < 16 else nut[6]
            put_px(img, hx_p, hy_p, lit_c)

    # Pointed woody walnut apex nubs at left (x=3,y=8..9) and right (x=28,y=8..9)
    put_px(img, 3, 8, nut[6])
    put_px(img, 3, 9, nut[4])
    put_px(img, 2, 8, nut[0])
    put_px(img, 2, 9, nut[0])
    put_px(img, 28, 8, nut[4])
    put_px(img, 28, 9, nut[2])
    put_px(img, 29, 8, nut[0])
    put_px(img, 29, 9, nut[0])

    # 4. Curved green stem handle arching above the top seam (x=11..20, y=0..5)
    # Anchored onto the walnut top plane at (11..12, 4..5) and (19..20, 4..5)
    handle_outline = [
        (13, 0), (14, 0), (15, 0), (16, 0), (17, 0), (18, 0),
        (11, 1), (12, 1), (19, 1), (20, 1),
        (10, 2), (21, 2),
        (10, 3), (21, 3),
        (10, 4), (21, 4),
        (13, 3), (14, 3), (15, 3), (16, 3), (17, 3), (18, 3),
        (13, 4), (18, 4),
        (11, 5), (12, 5), (19, 5), (20, 5),
    ]
    # Clear transparent gap under the handle arch (x=14..17, y=3 works as underside outline, y=4 is top of walnut!)
    # Let's check walnut top at x=14..17: at x=15.5, cy=8.7, ry=5.4 => top of walnut is y=3.3 (outline at y=4)!
    # Perfect! So y=3 is a crisp 1px gap/underside outline, or let's drop walnut top center by 1px to y=5 so there's
    # an unmistakable open window under the curved stem handle!
    for x in range(13, 19):
        put_px(img, x, 3, (0, 0, 0, 0))
        put_px(img, x, 4, (0, 0, 0, 0))
        put_px(img, x, 5, nut[0])
        put_px(img, x, 6, nut[6] if x < 17 else nut[5])

    # Draw thick curved green stem handle with open daylight hole at x=14..17, y=3..4!
    stem_fill = {
        # Top arch bar
        (13, 1): stm[6], (14, 1): stm[6], (15, 1): stm[6], (16, 1): stm[5], (17, 1): stm[5], (18, 1): stm[4],
        (12, 2): stm[6], (13, 2): stm[5], (14, 2): stm[4], (15, 2): stm[4], (16, 2): stm[4], (17, 2): stm[3], (18, 2): stm[4], (19, 2): stm[3],
        # Left stem leg + woody leaf-bud node
        (11, 3): stm[5], (12, 3): stm[4],
        (11, 4): stm[5], (12, 4): stm[3],
        (11, 5): stm[4], (12, 5): stm[2],
        # Right stem leg
        (19, 3): stm[4], (20, 3): stm[3],
        (19, 4): stm[3], (20, 4): stm[2],
        (19, 5): stm[2], (20, 5): stm[1],
    }
    # Outline stem handle with darkest foliage shade (stm[0])
    for (sx, sy) in list(stem_fill.keys()):
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in stem_fill:
                # Keep daylight hole at x=14..17, y=4 transparent!
                if 14 <= nx <= 17 and ny == 4:
                    continue
                put_px(img, nx, ny, stm[0])

    for (sx, sy), col in stem_fill.items():
        put_px(img, sx, sy, col)

    # Cute little woody/green stem node nub on top-left of handle (x=10, y=1..2)
    put_px(img, 10, 1, stm[0])
    put_px(img, 11, 1, stm[6])
    put_px(img, 10, 2, stm[0])

    # Ensure daylight opening under handle (x=14..17, y=4) is pure transparent (alpha 0)
    for x in range(14, 18):
        put_px(img, x, 4, (0, 0, 0, 0))
    put_px(img, 13, 4, stm[0])
    put_px(img, 18, 4, stm[0])

    # 5. Red latch in front clasping across the walnut seam! (centered x=14..17, y=7..11)
    # Outline in red[0] (#3a1030), body shaded in red[2..5]
    for y in range(7, 12):
        for x in range(13, 19):
            if x in (13, 18) or y in (7, 11):
                # Rounded corners on latch plate
                if (x in (13, 18)) and (y in (7, 11)):
                    continue
                put_px(img, x, y, red[0])

    # Fill red clasp plate (x=14..17, y=8..10) + top catch crossing seam at y=7
    put_px(img, 14, 7, red[0])
    put_px(img, 15, 7, red[5])  # top hook crossing the seam
    put_px(img, 16, 7, red[4])
    put_px(img, 17, 7, red[0])
    put_px(img, 15, 6, red[0])
    put_px(img, 16, 6, red[0])

    # Front red latch face (lit top-left)
    put_px(img, 14, 8, red[5])
    put_px(img, 15, 8, red[5])
    put_px(img, 16, 8, red[4])
    put_px(img, 17, 8, red[3])

    put_px(img, 14, 9, red[4])
    put_px(img, 15, 9, red[3])  # latch button / toggle indent
    put_px(img, 16, 9, red[2])
    put_px(img, 17, 9, red[2])

    put_px(img, 14, 10, red[3])
    put_px(img, 15, 10, red[3])
    put_px(img, 16, 10, red[2])
    put_px(img, 17, 10, red[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-peapod-settee": (draw_peapod_settee(), (48, 32)),
        "fa-thimble-stove": (draw_thimble_stove(), (32, 32)),
        "fa-walnut-suitcase": (draw_walnut_suitcase(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()