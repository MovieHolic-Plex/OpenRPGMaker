import sys
import os
import math
import random
from pathlib import Path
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def fill_ellipse_px(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r, g, b)} at ({x},{y})")


def draw_stone_balanced_on_root():
    """
    32x32 px.
    Gnarled brown/ochre tree root arching up and over the ground with an open air gap
    underneath the arch, and a smooth round grey/blue-grey river stone resting cleanly
    ON TOP of the crown of the arch (not encircled inside a loop, avoiding any eye look).
    Strict 3/4 top-down perspective, top-left lighting.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    soil = PAL["soil"]
    stone_pal = PAL["kawara"]  # smooth blue-grey river stone ramp
    moss = PAL["moss"]

    # 1. Opaque ground contact shadows under left foot, right foot, and softly beneath arch
    fill_ellipse_px(img, 7.0, 27.5, 5.5, 2.2, soil[0])
    fill_ellipse_px(img, 24.5, 27.5, 5.5, 2.2, soil[0])
    # Cast shadow on ground directly under the raised arch bridge
    fill_ellipse_px(img, 16.0, 28.0, 7.5, 1.8, soil[0])
    fill_ellipse_px(img, 16.0, 27.5, 5.0, 1.1, soil[1])

    # 2. Build the gnarled arching root mask & depth map
    # Arch spline from left ground roots -> rising over crown at y=16.5 -> descending right roots
    root_mask = set()
    root_center_y = {}

    # Main arch centerline points (x from 3 to 28)
    for x in range(3, 29):
        t = (x - 15.5) / 11.5
        # Parabolic arch peaking around x=15.5, y=17.2; feet at y=26.5
        cy = 17.2 + 9.2 * (t * t)
        # Slight gnarly organic wave
        cy += 0.6 * math.sin(x * 0.7)
        root_center_y[x] = cy
        # Thickness: thicker at base feet and sturdy at crown
        rad = 3.1 + 0.6 * abs(t)
        for y in range(int(cy - rad - 1), int(cy + rad + 2)):
            if abs(y - cy) <= rad:
                if y <= 28:
                    root_mask.add((x, y))

    # Secondary splayed root toes on left (entering soil) and right (entering soil)
    left_toes = [
        [(2, 27), (3, 26), (4, 26), (5, 25), (2, 28), (3, 27), (4, 27)],
        [(5, 28), (6, 28), (7, 27), (8, 27), (6, 29), (7, 28)],
        [(1, 25), (2, 25), (3, 24), (4, 24)],
    ]
    right_toes = [
        [(27, 25), (28, 26), (29, 26), (30, 27), (28, 27), (29, 27)],
        [(24, 27), (25, 28), (26, 28), (25, 29), (26, 29)],
        [(28, 24), (29, 24), (30, 25)],
    ]
    for group in left_toes + right_toes:
        for px_pt in group:
            root_mask.add(px_pt)

    # Small side gnarl / knot bump on left shoulder and right flank so it reads unmistakably as gnarled root
    gnarl_pts = [
        (9, 17), (10, 17), (8, 18),
        (21, 18), (22, 18), (22, 19),
    ]
    for pt in gnarl_pts:
        root_mask.add(pt)

    # Carve clean open gap under the arch so the arch clearly bridges OVER the ground
    for x in range(10, 22):
        gap_top = int(round(root_center_y[x] + 3.0))
        for y in range(gap_top, 27):
            if (x, y) in root_mask:
                root_mask.remove((x, y))

    # Render root pixels with 3/4 top-down cylindrical wood shading + bark grain
    for (x, y) in sorted(root_mask):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in root_mask:
                is_edge = True
                break

        cy = root_center_y.get(x, 26.0)
        rel_y = y - cy  # negative = top plane of root, positive = front/underside face

        if is_edge:
            # Outline with darkest shade of wood ramp
            if rel_y < -1.5 and 6 <= x <= 24:
                col = wood[1]  # slightly softer dark top-left outline
            else:
                col = wood[0]
        else:
            # 3/4 view top plane vs front face + top-left light source
            light_bias = -0.05 * (x - 15)
            v = rel_y - light_bias
            # Gnarled longitudinal bark ridges along the curve
            grain = math.sin((y - cy) * 2.4 + x * 0.45)
            if v < -1.3:
                col = wood[6] if (x < 17 and grain > -0.2) else wood[5]
            elif v < -0.2:
                col = wood[5] if grain > 0.1 else wood[4]
            elif v < 1.0:
                col = wood[4] if grain > 0.2 else wood[3]
            elif v < 2.1:
                col = wood[2]
            else:
                col = wood[1]
        put_px(img, x, y, col)

    # Add crisp gnarled bark crease lines and tiny moss flecks near root base
    creases = [
        (6, 23, wood[2]), (7, 22, wood[2]), (8, 21, wood[2]),
        (11, 18, wood[2]), (12, 18, wood[3]),
        (19, 18, wood[2]), (20, 19, wood[2]),
        (23, 21, wood[1]), (24, 22, wood[1]), (25, 24, wood[1]),
        (5, 26, wood[5]), (6, 25, wood[5]),
        (9, 18, wood[6]), (10, 17, wood[5]),
    ]
    for x, y, c in creases:
        if (x, y) in root_mask:
            put_px(img, x, y, c)

    # Small moss accent on damp lower left root toe
    moss_pts = [(4, 25, moss[3]), (5, 25, moss[4]), (4, 26, moss[2]), (26, 26, moss[2]), (27, 26, moss[3])]
    for x, y, c in moss_pts:
        if (x, y) in root_mask:
            put_px(img, x, y, c)

    # 3. Contact shadow where the river stone sits ON TOP of the root arch crown
    for x in range(11, 21):
        for y in range(14, 17):
            if (x, y) in root_mask:
                if y == 15:
                    put_px(img, x, y, wood[0])
                elif y == 16 and 12 <= x <= 19:
                    put_px(img, x, y, wood[1])

    # 4. Smooth round grey/blue-grey river stone balanced ON TOP of the arch
    # Positioned high (center=(15.5, 9.8), rx=6.2, ry=5.3), completely above the arch crown!
    scx, scy = 15.5, 9.8
    srx, sry = 6.3, 5.2
    stone_mask = set()
    for y in range(3, 17):
        for x in range(8, 24):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            # Slightly flatter bottom so it looks stably balanced by gravity on the root crown
            if dy > 0:
                dy_adj = dy * 1.08
            else:
                dy_adj = dy
            if dx * dx + dy_adj * dy_adj <= 1.0:
                stone_mask.add((x, y))

    for (x, y) in sorted(stone_mask):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in stone_mask:
                is_edge = True
                break

        if is_edge:
            # Material-colored outline from kawara (blue-grey stone) ramp
            if y < scy and x < scx + 2:
                col = stone_pal[1]
            else:
                col = stone_pal[0]
        else:
            # Smooth 3/4 top-down river pebble shading: broad top plane lit from top-left,
            # rounded front-bottom face shaded darker, subtle water-worn mineral sheen
            lx = (x - (scx - 2.1)) / srx
            ly = (y - (scy - 1.9)) / sry
            dist = math.sqrt(lx * lx + ly * ly)

            if dist < 0.28:
                col = stone_pal[7]  # crisp top-left river stone highlight
            elif dist < 0.55:
                col = stone_pal[6]
            elif dist < 0.85:
                col = stone_pal[5]
            elif dist < 1.15:
                col = stone_pal[4]
            elif dist < 1.42:
                col = stone_pal[3]
            else:
                col = stone_pal[2]

            # Subtle natural mineral band across pebble so it reads stony, not plastic
            if (x + y * 2) % 11 == 0 and col in (stone_pal[4], stone_pal[5]):
                col = stone_pal[5] if col == stone_pal[4] else stone_pal[4]

        put_px(img, x, y, col)

    # Extra reflected bounce-light pixel on bottom-left rim of stone from ochre wood
    if (12, 13) in stone_mask:
        put_px(img, 12, 13, stone_pal[3])

    return img


def draw_yellow_birch_snag():
    """
    32x48 px.
    Broken pale/buff yellow-birch stump/snag in strict 3/4 top-down view:
    - Clearly visible jagged, splintered broken heartwood top plane (approx 28-35% of object height)
    - Pale buff/cream peeling birch bark with horizontal dark lenticels and curled papery strips
    - Wedge of bark lifting/peeling away near the base exposing warm inner wood
    - Many (6) small scattered woodpecker holes arranged in a single vertical line along one side
      (right-of-center line, x ~ 18..20), NO two holes side-by-side (zero face pareidolia).
    """
    random.seed(42)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    cream = PAL["cream"]        # pale buff yellow-birch outer bark
    cedar = PAL["cedar"]        # inner golden-tan exposed wood & heartwood top
    wood = PAL["wood"]          # dark inner crevices, bark underside, deep holes
    darkwood = PAL["darkwood"]  # deepest hole interior
    soil = PAL["soil"]          # ground contact shadow
    moss = PAL["moss"]          # tiny base moss detail

    # 1. Ground contact shadow at base (y = 41..46)
    fill_ellipse_px(img, 16.0, 43.5, 12.0, 3.2, soil[0])
    fill_ellipse_px(img, 16.0, 43.0, 9.5, 2.2, soil[1])

    # 2. Define trunk geometry (x from 6 to 25, flaring at base roots x 4..27, y from 5 to 44)
    def trunk_bounds(y):
        # Main cylinder x: 7..24, flaring gently below y=36 into root buttresses
        if y < 35:
            lx = 7
            rx = 24
        else:
            flare = (y - 34) * 0.35
            lx = int(round(7 - flare))
            rx = int(round(24 + flare * 0.9))
        return lx, rx

    # Jagged broken top rim profile:
    # Back rim (far edge of broken top, higher up on canvas: y around 5..10, sloping + jagged)
    back_rim_y = {
        7: 11, 8: 9, 9: 7, 10: 6, 11: 8, 12: 6, 13: 5, 14: 7,
        15: 6, 16: 8, 17: 7, 18: 9, 19: 8, 20: 10, 21: 9, 22: 11, 23: 12, 24: 13
    }
    # Front rim (near edge where top break meets front bark cylinder: y around 15..19, sloping break)
    # Gives a rich 3/4 top plane ~10-12 px tall (about 28-32% of total 39px snag height)
    front_rim_y = {
        7: 15, 8: 16, 9: 16, 10: 17, 11: 18, 12: 17, 13: 18, 14: 19,
        15: 19, 16: 18, 17: 19, 18: 20, 19: 19, 20: 18, 21: 18, 22: 17, 23: 16, 24: 15
    }

    # Bottom base hemline (organic root flare at bottom)
    base_bottom_y = {}
    for x in range(3, 29):
        if x < 8:
            base_bottom_y[x] = 43 + (1 if x in (5, 6) else 0)
        elif x < 14:
            base_bottom_y[x] = 44 + (1 if x in (10, 11, 12) else 0)
        elif x < 20:
            base_bottom_y[x] = 44
        else:
            base_bottom_y[x] = 43 + (1 if x in (22, 23, 24) else 0)

    trunk_mask = set()
    top_plane_mask = set()

    for y in range(4, 46):
        lx, rx = trunk_bounds(y)
        for x in range(lx, rx + 1):
            by_bottom = base_bottom_y.get(x, 43)
            if y > by_bottom:
                continue
            x_clamped = max(7, min(24, x))
            top_y = back_rim_y[x_clamped]
            front_y = front_rim_y[x_clamped]
            if y >= top_y:
                trunk_mask.add((x, y))
                if y <= front_y:
                    top_plane_mask.add((x, y))

    # Add two sharp vertical wood splinters sticking up on the left-back jagged break
    splinters = [
        (10, 5), (13, 4), (15, 5), (17, 6)
    ]
    for sx, sy in splinters:
        trunk_mask.add((sx, sy))
        top_plane_mask.add((sx, sy))

    # 3. Render the jagged broken heartwood TOP PLANE (3/4 perspective visible top)
    for (x, y) in sorted(top_plane_mask):
        x_c = max(7, min(24, x))
        is_outer = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            if (x + dx, y + dy) not in trunk_mask:
                is_outer = True
                break

        if is_outer:
            col = cedar[1] if x < 16 else cedar[0]
        elif y == front_rim_y[x_c]:
            # Crisp broken bark collar edge separating top plane from front bark face
            col = cream[6] if x < 16 else cream[4]
        else:
            # Concentric / splintered heartwood rings in 3/4 foreshortened ellipse
            rcx, rcy = 15.5, 13.0
            rd = math.sqrt(((x - rcx) / 7.5) ** 2 + ((y - rcy) / 4.5) ** 2)
            # Jagged radial splinter ridges
            ridge = (x * 3 + y) % 4
            if rd < 0.28:
                col = cedar[3]  # darker pith center
            elif rd < 0.55:
                col = cedar[5] if ridge != 0 else cedar[4]
            elif rd < 0.82:
                col = cedar[6] if (x < 17 and ridge != 1) else cedar[5]
            else:
                col = cedar[6] if x < 15 else cedar[4]

            # Sloping fracture step shadow across top break so jagged steps have 3D depth
            if x in (11, 16, 20) and y < front_rim_y[x_c] - 1:
                col = cedar[3]
        put_px(img, x, y, col)

    # 4. Render the FRONT CYLINDER FACE (pale yellow-birch buff bark, top-left lighting)
    front_mask = trunk_mask - top_plane_mask
    for (x, y) in sorted(front_mask):
        lx, rx = trunk_bounds(y)
        is_side_or_bottom = False
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            if (x + dx, y + dy) not in trunk_mask:
                is_side_or_bottom = True
                break

        if is_side_or_bottom:
            # Darkest shade of cream/wood ramp for outline (never #000000)
            col = cream[0] if x < 18 else wood[0]
        else:
            # Cylindrical horizontal shading from left (lit) to right (shaded)
            width = max(1, rx - lx)
            nx = (x - lx) / width  # 0.0 left -> 1.0 right
            # Slight vertical darkening near damp ground base
            base_darken = 0.08 if y > 39 else (0.04 if y > 36 else 0.0)
            s = nx + base_darken

            if s < 0.14:
                col = cream[4]  # soft core turn on far left edge
            elif s < 0.42:
                col = cream[6]  # bright lit pale buff birch face
            elif s < 0.65:
                col = cream[5]  # mid-light buff
            elif s < 0.82:
                col = cream[3]  # shaded right side
            else:
                col = cream[2]  # deep cylinder terminator right

        put_px(img, x, y, col)

    # 5. Wedge of bark lifting / peeling away at the base (left-front base x=8..15, y=34..43)
    # Exposes darker golden-brown inner wood underneath + curled papery bark flap lifting to the left
    wedge_inner = [
        (10, 36), (11, 36),
        (10, 37), (11, 37), (12, 37),
        (9, 38), (10, 38), (11, 38), (12, 38),
        (9, 39), (10, 39), (11, 39), (12, 39), (13, 39),
        (9, 40), (10, 40), (11, 40), (12, 40), (13, 40),
        (8, 41), (9, 41), (10, 41), (11, 41), (12, 41), (13, 41), (14, 41),
        (8, 42), (9, 42), (10, 42), (11, 42), (12, 42), (13, 42), (14, 42),
        (9, 43), (10, 43), (11, 43), (12, 43), (13, 43),
    ]
    wedge_set = set(wedge_inner)
    for (x, y) in wedge_inner:
        if (x, y) in front_mask:
            # Deep shadow directly under the lifted bark lip on top/left of wedge
            if (x - 1, y) not in wedge_set or (x, y - 1) not in wedge_set:
                put_px(img, x, y, wood[2])
            elif x < 11:
                put_px(img, x, y, wood[3])
            else:
                put_px(img, x, y, cedar[3] if y < 41 else wood[4])

    # Curled lifting bark flap peeling outward on the left edge of the base wedge
    peel_flap = [
        (6, 37, cream[0]), (7, 36, cream[0]), (8, 35, cream[1]),
        (7, 37, cream[6]), (8, 36, cream[6]), (9, 35, cream[5]),
        (6, 38, cream[0]), (7, 38, cream[5]), (8, 37, cedar[4]),
        (5, 39, cream[0]), (6, 39, cream[6]), (7, 39, cedar[4]),
        (5, 40, cream[0]), (6, 40, cream[5]), (7, 40, wood[2]),
    ]
    for x, y, c in peel_flap:
        put_px(img, x, y, c)

    # 6. Additional curling papery birch bark curls along left & right silhouette edges
    extra_peels = [
        # Upper-left papery curl
        (5, 22, cream[0]), (6, 21, cream[0]), (6, 22, cream[6]), (6, 23, cream[5]), (5, 23, cream[0]),
        (6, 24, cedar[4]),
        # Mid-right papery curl sticking out
        (25, 27, cream[0]), (25, 28, cream[4]), (26, 28, cream[0]),
        (25, 29, cedar[3]), (26, 29, cream[3]), (27, 29, cream[0]),
        (26, 30, cream[0]),
        # Small top-right bark curl just below rim
        (25, 18, cream[0]), (25, 19, cream[4]), (26, 19, cream[0]), (25, 20, cream[0]),
    ]
    for x, y, c in extra_peels:
        put_px(img, x, y, c)

    # 7. Characteristic horizontal birch lenticel dashes & subtle peeling seams
    # Placed carefully away from the vertical woodpecker hole line (x = 18..20)
    lenticels = [
        (9, 20, 3), (13, 22, 2), (8, 25, 3), (12, 27, 3),
        (9, 30, 2), (13, 32, 3), (8, 34, 2), (14, 35, 2),
        (21, 21, 2), (22, 26, 2), (21, 33, 2), (22, 38, 2),
        (15, 41, 2),
    ]
    for lx_start, ly, length in lenticels:
        for i in range(length):
            px_x = lx_start + i
            if (px_x, ly) in front_mask and (px_x, ly) not in wedge_set:
                cur = get_px(img, px_x, ly)
                if cur in (cream[6], cream[5]):
                    put_px(img, px_x, ly, cream[2])
                elif cur in (cream[4], cream[3]):
                    put_px(img, px_x, ly, cream[1])

    # 8. Many small scattered woodpecker holes in ONE vertical line along one side (right-of-center)
    # Strictly NO two holes side-by-side at the same y! Slightly staggered x (17..19) descending
    # from y=21 down to y=39: 6 distinct small holes with bright chiselled lower wood rims.
    holes = [
        (18, 21, 1, 2),  # (x, y, w, h) -> small vertical oval/slot 1x2
        (19, 24, 2, 1),  # tiny 2x1 peck
        (17, 27, 2, 2),  # small 2x2 foraging hole
        (19, 31, 1, 2),  # small 1x2 slot
        (18, 34, 2, 2),  # small 2x2 foraging hole
        (19, 38, 1, 2),  # small lower 1x2 peck
    ]
    for hx, hy, hw, hh in holes:
        # Chiselled pale inner-wood bevel on bottom/right rim catching top-left light
        for dy in range(-1, hh + 1):
            for dx in range(-1, hw + 1):
                rx_p, ry_p = hx + dx, hy + dy
                if 0 <= dx < hw and 0 <= dy < hh:
                    continue
                if (rx_p, ry_p) in front_mask:
                    if dy == hh or dx == hw:
                        put_px(img, rx_p, ry_p, cedar[5])  # freshly chipped wood rim catching light
                    elif dy == -1:
                        put_px(img, rx_p, ry_p, cream[2])  # slight upper bark indentation
        # Dark cavity pixels inside hole
        for dy in range(hh):
            for dx in range(hw):
                put_px(img, hx + dx, hy + dy, darkwood[0] if dy == 0 else wood[0])

    # 9. Tiny touch of damp forest moss at the root toes
    moss_accents = [
        (5, 42, moss[2]), (6, 42, moss[3]), (6, 43, moss[1]),
        (24, 42, moss[2]), (25, 42, moss[1]), (23, 43, moss[2]),
    ]
    for x, y, c in moss_accents:
        if (x, y) in front_mask:
            put_px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stone-balanced-on-root": (draw_stone_balanced_on_root(), (32, 32)),
        "fa-yellow-birch-snag": (draw_yellow_birch_snag(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()