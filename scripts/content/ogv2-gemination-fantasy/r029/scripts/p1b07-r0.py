import math
import os
import pathlib
import random
import sys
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def is_edge(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-fairy-daisy-parade-float (48x32)
# ---------------------------------------------------------------------------
def draw_daisy_parade_float() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft stepped opaque contact shadow on ground
    for y in range(24, 31):
        for x in range(4, 44):
            d_main = ((x - 24.5) / 18.5) ** 2 + ((y - 27.2) / 2.9) ** 2
            d_wl = ((x - 15.5) / 6.0) ** 2 + ((y - 28.8) / 1.9) ** 2
            d_wr = ((x - 33.5) / 6.0) ** 2 + ((y - 28.8) / 1.9) ** 2
            d = min(d_main, d_wl, d_wr)
            if d <= 0.62:
                set_px(img, x, y, PAL["asphalt"][0])
            elif d <= 1.0:
                set_px(img, x, y, PAL["asphalt"][1])

    # 2. Front-left fairy wagon pull tongue & golden hitch ring
    tongue_pts = [
        (3, 20), (4, 20), (4, 21), (5, 21), (6, 21), (7, 22), (8, 22),
        (5, 22), (6, 22), (7, 23), (8, 23),
    ]
    tongue_set = set(tongue_pts)
    for x, y in tongue_pts:
        if (x, y - 1) not in tongue_set and x >= 5:
            set_px(img, x, y, PAL["foliage"][3])
        else:
            set_px(img, x, y, PAL["foliage"][0])
    # Golden parade hitch loop at tip
    ring_fill = {
        (1, 20): PAL["yellow"][0], (2, 19): PAL["yellow"][0], (3, 19): PAL["yellow"][0],
        (2, 20): PAL["yellow"][4], (3, 20): PAL["yellow"][3],
        (1, 21): PAL["yellow"][0], (2, 21): PAL["yellow"][2], (3, 21): PAL["yellow"][0],
    }
    for (rx, ry), col in ring_fill.items():
        set_px(img, rx, ry, col)

    # 3. Far-side back wheel hints peeking under chassis corners
    for bx_c in (9.5, 39.5):
        for y in range(21, 27):
            for x in range(int(bx_c - 3), int(bx_c + 4)):
                dist = math.hypot(x - bx_c, y - 23.5)
                if dist <= 2.7:
                    if dist > 1.8:
                        set_px(img, x, y, PAL["wood"][0])
                    else:
                        set_px(img, x, y, PAL["wood"][1])

    # 4. Low green wagon bed / side apron visible beneath petals
    wagon_mask: set[tuple[int, int]] = set()
    for x in range(7, 42):
        sag = 1 if 12 <= x <= 36 else 0
        y_top = 18 + sag
        y_bot = 24 + sag
        for y in range(y_top, y_bot + 1):
            wagon_mask.add((x, y))

    for x, y in wagon_mask:
        if is_edge(wagon_mask, x, y):
            set_px(img, x, y, PAL["foliage"][0])
        else:
            sag = 1 if 12 <= x <= 36 else 0
            rel_y = y - (18 + sag)
            lit = x < 26
            if rel_y <= 1:
                set_px(img, x, y, PAL["foliage"][4] if lit else PAL["foliage"][3])
            elif rel_y == 2:
                # Shadow cast directly beneath overhanging daisy petals
                set_px(img, x, y, PAL["foliage"][1])
            elif rel_y == 3:
                set_px(img, x, y, PAL["foliage"][4] if lit else PAL["foliage"][2])
            elif rel_y == 4:
                set_px(img, x, y, PAL["foliage"][3] if lit else PAL["foliage"][2])
            else:
                set_px(img, x, y, PAL["foliage"][1])

    # Festive gold trim rivets along the green wagon side plank between wheels
    for sx in (21, 24, 27):
        set_px(img, sx, 23, PAL["yellow"][4] if sx <= 24 else PAL["yellow"][3])

    # 5. Two chunky chestnut wheels visible below the petals (3/4 cylindrical depth)
    def draw_chestnut_wheel(cx: float, cy: float) -> None:
        # 3D tire tread thickness shifted +1.7px right
        tread_mask: set[tuple[int, int]] = set()
        for y in range(int(cy - 5), int(cy + 6)):
            for x in range(int(cx - 4), int(cx + 7)):
                if math.hypot((x - (cx + 1.6)) * 0.96, y - cy) <= 4.35:
                    tread_mask.add((x, y))
        for x, y in tread_mask:
            if is_edge(tread_mask, x, y):
                set_px(img, x, y, PAL["wood"][0])
            else:
                if y < cy - 1:
                    set_px(img, x, y, PAL["wood"][3])
                elif y <= cy + 1:
                    set_px(img, x, y, PAL["wood"][2])
                else:
                    set_px(img, x, y, PAL["wood"][1])

        # Front circular chestnut wheel face
        face_mask: set[tuple[int, int]] = set()
        for y in range(int(cy - 5), int(cy + 6)):
            for x in range(int(cx - 5), int(cx + 6)):
                if math.hypot(x - cx, y - cy) <= 4.35:
                    face_mask.add((x, y))

        for x, y in face_mask:
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if is_edge(face_mask, x, y):
                set_px(img, x, y, PAL["wood"][0])
            elif r >= 2.45:
                # Chunky wooden wheel rim shaded from top-left
                l_val = -(dx * 0.65 + dy * 0.75)
                if l_val > 1.3:
                    set_px(img, x, y, PAL["floorwood"][5])
                elif l_val > 0.2:
                    set_px(img, x, y, PAL["floorwood"][4])
                elif l_val > -1.1:
                    set_px(img, x, y, PAL["floorwood"][3])
                else:
                    set_px(img, x, y, PAL["floorwood"][2])
            elif r > 1.45:
                # Recessed spoke channel + cross spokes
                if abs(dx) <= 0.6 or abs(dy) <= 0.6:
                    set_px(img, x, y, PAL["floorwood"][3] if (dx + dy) <= 0 else PAL["floorwood"][2])
                else:
                    set_px(img, x, y, PAL["wood"][2])
            else:
                # Protruding chestnut hubcap
                if dx <= -0.2 and dy <= -0.2:
                    set_px(img, x, y, PAL["floorwood"][5])
                elif dx + dy <= 0.5:
                    set_px(img, x, y, PAL["floorwood"][4])
                else:
                    set_px(img, x, y, PAL["wood"][2])

    draw_chestnut_wheel(14.5, 25.0)
    draw_chestnut_wheel(33.0, 25.0)

    # 6. Enormous white daisy lying face-up on the wagon (14 plump foreshortened petals)
    dcx, dcy = 24.5, 11.2
    num_petals = 14
    petals_data = []
    for k in range(num_petals):
        theta = (2.0 * math.pi * k / num_petals) + (math.pi / num_petals)
        is_primary = (k % 2 == 0)
        r_max = 20.6 if is_primary else 19.3
        depth_order = math.sin(theta) + (0.08 if is_primary else 0.0)
        petals_data.append((depth_order, k, theta, r_max, is_primary))

    petals_data.sort(key=lambda item: item[0])

    all_petal_masks: list[tuple[float, int, float, float, set[tuple[int, int]], dict[tuple[int, int], tuple[float, float, float]]]] = []
    union_daisy_mask: set[tuple[int, int]] = set()

    for depth_order, k, theta, r_max, is_primary in petals_data:
        ca, sa = math.cos(theta), math.sin(theta)
        pmask: set[tuple[int, int]] = set()
        pinfo: dict[tuple[int, int], tuple[float, float, float]] = {}

        for y in range(1, 24):
            for x in range(2, 47):
                # Invert approximate droop to evaluate in flat flower plane
                dx = x - dcx
                # Iterative 2-step inverse for gentle outer petal droop
                dy_raw = y - dcy
                r_est = math.hypot(dx, dy_raw / 0.48)
                droop = 1.35 * max(0.0, (r_est - 11.0) / 9.5) ** 1.4
                vx = dx
                vy = (dy_raw - droop) / 0.47

                along = vx * ca + vy * sa
                across = -vx * sa + vy * ca
                if 3.5 <= along <= r_max:
                    t = (along - 3.5) / (r_max - 3.5)
                    # Plump obovate daisy petal envelope with rounded tip
                    half_w = 1.9 + 2.35 * math.sin(math.pi * (t ** 0.72))
                    if t > 0.75:
                        tip_t = (t - 0.75) / 0.25
                        half_w *= math.sqrt(max(0.0, 1.0 - 0.55 * (tip_t ** 2)))
                    if abs(across) <= half_w:
                        pmask.add((x, y))
                        pinfo[(x, y)] = (t, across / max(0.1, half_w), along)

        # Front/side petals get 1px lower thickness for 3D volume
        if math.sin(theta) > -0.15:
            thick_px = {(x, y + 1) for (x, y) in pmask if (x, y + 1) not in pmask and y + 1 <= 22}
            union_daisy_mask |= thick_px
        union_daisy_mask |= pmask
        all_petal_masks.append((depth_order, k, theta, r_max, pmask, pinfo))

    # Paint daisy petals back-to-front
    for depth_order, k, theta, r_max, pmask, pinfo in all_petal_masks:
        ca, sa = math.cos(theta), math.sin(theta)
        # First draw front petal thickness rim where applicable
        if math.sin(theta) > -0.15:
            for x, y in pmask:
                ty = y + 1
                if (x, ty) not in pmask and ty <= 22:
                    if is_edge(union_daisy_mask, x, ty):
                        set_px(img, x, ty, PAL["white"][0])
                    else:
                        set_px(img, x, ty, PAL["white"][1] if x >= dcx else PAL["white"][2])

        # Directional light on this petal (top-left light source)
        petal_light = -(ca * 0.58 + sa * 0.81)
        for (x, y), (t, u_across, along) in pinfo.items():
            if is_edge(union_daisy_mask, x, y):
                set_px(img, x, y, PAL["white"][0])
                continue
            if is_edge(pmask, x, y):
                # Clean overlap seam between adjacent white petals
                seam_col = PAL["white"][2] if (petal_light > 0.0 and u_across < 0) else PAL["white"][1]
                set_px(img, x, y, seam_col)
                continue

            # Subtle cup shadow near yellow center dome + longitudinal petal ridge
            dome_shadow = -0.55 if (along < 8.4 and (x > dcx - 1 or y > dcy)) else 0.0
            vein_dip = -0.22 if (abs(u_across) < 0.22 and 0.2 < t < 0.78) else 0.0
            crown_boost = 0.25 * (1.0 - (u_across ** 2))
            shade_val = petal_light * 0.75 + crown_boost + dome_shadow + vein_dip + (0.15 if t > 0.5 else 0.0)

            if shade_val > 0.58:
                col = PAL["white"][6]
            elif shade_val > 0.22:
                col = PAL["white"][5]
            elif shade_val > -0.15:
                col = PAL["white"][4]
            elif shade_val > -0.52:
                col = PAL["white"][3]
            else:
                col = PAL["white"][2]
            set_px(img, x, y, col)

    # 7. Domed yellow center of the daisy (projected 3D hemisphere + pollen floret texture)
    dome_rx, dome_ry, dome_h = 7.2, 3.7, 3.8
    dome_cy = 11.4
    dome_mask: set[tuple[int, int]] = set()
    dome_normals: dict[tuple[int, int], tuple[float, float, float]] = {}

    # Sample densely in parametric (u, v) on unit disk to build exact projected 3D dome
    steps = 90
    for iu in range(-steps, steps + 1):
        u = iu / steps
        for iv in range(-steps, steps + 1):
            v = iv / steps
            r2 = u * u + v * v
            if r2 <= 1.0:
                z = math.sqrt(max(0.0, 1.0 - r2))
                sx = int(round(dcx + u * dome_rx))
                sy = int(round(dome_cy + v * dome_ry - z * dome_h))
                pt = (sx, sy)
                # Keep topmost front surface normal
                if pt not in dome_normals or (z + v * 0.35) > (dome_normals[pt][2] + dome_normals[pt][1] * 0.35):
                    dome_mask.add(pt)
                    dome_normals[pt] = (u, v, z)

    for (x, y) in dome_mask:
        nx, ny, nz = dome_normals[(x, y)]
        if is_edge(dome_mask, x, y):
            # Darkest shade of yellow ramp outlines the domed yellow center
            if y >= dome_cy + 1 or x >= dcx + 3:
                set_px(img, x, y, PAL["yellow"][0])
            else:
                set_px(img, x, y, PAL["yellow"][0] if y <= 7 else PAL["yellow"][1])
            continue

        # Top-left-above lighting
        dot = (-0.55 * nx) + (-0.55 * ny) + (0.63 * nz)
        floret = ((x * 3 + y * 5) % 4 == 0)
        floret_hi = ((x + y) % 3 == 0)

        if dot > 0.74:
            col = PAL["yellow"][5] if floret_hi else PAL["yellow"][4]
        elif dot > 0.48:
            col = PAL["yellow"][5] if (dot > 0.64 and floret_hi) else PAL["yellow"][4]
        elif dot > 0.18:
            col = PAL["orange"][3] if floret else PAL["yellow"][3]
        elif dot > -0.12:
            col = PAL["yellow"][2] if not floret else PAL["orange"][2]
        else:
            col = PAL["yellow"][1]
        set_px(img, x, y, col)

    _ = rng
    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-fairy-rosehip-sugar-bowl (32x32)
# ---------------------------------------------------------------------------
def draw_rosehip_sugar_bowl() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Stepped opaque contact shadow underneath the broad green leaf
    for y in range(24, 31):
        for x in range(2, 30):
            d = ((x - 16.0) / 13.5) ** 2 + ((y - 27.2) / 3.1) ** 2
            if d <= 0.62:
                set_px(img, x, y, PAL["asphalt"][0])
            elif d <= 0.98:
                set_px(img, x, y, PAL["asphalt"][1])

    # 2. Broad green rose leaf mat underneath bowl & leaning lid
    leaf_mask: set[tuple[int, int]] = set()
    for x in range(1, 29):
        t = (x - 1.0) / 27.0
        cy_leaf = 23.3 + 0.75 * math.sin((x - 14.0) / 7.5)
        base_ry = 5.5 * (t ** 0.58) * ((1.0 - t) ** 0.38) * 2.15
        serrate = 0.52 if (x % 3 == 1 and 4 <= x <= 25) else 0.0
        ry = base_ry + serrate
        for y in range(15, 30):
            if abs(y - cy_leaf) <= ry:
                leaf_mask.add((x, y))
    # Short leaf petiole stalk on far right
    for px_pt in [(28, 23), (29, 23), (29, 24), (30, 24)]:
        leaf_mask.add(px_pt)

    for x, y in leaf_mask:
        cy_leaf = 23.3 + 0.75 * math.sin((x - 14.0) / 7.5)
        if is_edge(leaf_mask, x, y):
            set_px(img, x, y, PAL["foliage"][0])
            continue

        # Cast shadows from bowl & leaning lid onto leaf top plane
        d_bowl_sh = ((x - 14.0) / 7.5) ** 2 + ((y - 23.5) / 3.0) ** 2
        d_lid_sh = ((x - 22.5) / 5.5) ** 2 + ((y - 24.8) / 2.6) ** 2
        if d_bowl_sh <= 1.0 or d_lid_sh <= 1.0:
            set_px(img, x, y, PAL["foliage"][1] if min(d_bowl_sh, d_lid_sh) < 0.72 else PAL["foliage"][2])
            continue

        # Central midrib and diagonal lateral leaf veins
        is_midrib = abs(y - cy_leaf) <= 0.48 and 3 <= x <= 27
        v_dist = (x - 6) - abs(y - cy_leaf) * 1.4
        is_lat_vein = (abs(v_dist % 6.0) < 0.65) and abs(y - cy_leaf) > 0.8 and x < 25

        if is_midrib:
            set_px(img, x, y, PAL["foliage"][6] if x < 11 else PAL["foliage"][5])
        elif is_lat_vein and x < 14:
            set_px(img, x, y, PAL["foliage"][5])
        else:
            lit_score = -(x - 15.0) * 0.08 - (y - 22.0) * 0.14
            if lit_score > 0.45:
                set_px(img, x, y, PAL["foliage"][5])
            elif lit_score > -0.15:
                set_px(img, x, y, PAL["foliage"][4])
            elif lit_score > -0.7:
                set_px(img, x, y, PAL["foliage"][3])
            else:
                set_px(img, x, y, PAL["foliage"][2])

    # 3. Hollow scarlet rosehip bowl (plump berry urn in 3/4 view)
    bcx = 13.0
    rim_cy = 8.5
    rim_rx, rim_ry = 7.4, 3.1

    bowl_mask: set[tuple[int, int]] = set()
    for y in range(5, 25):
        for x in range(3, 24):
            # Upper rim ellipse region
            d_rim = ((x - bcx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            if d_rim <= 1.0:
                bowl_mask.add((x, y))
            elif y >= 8:
                # Plump rosehip urn profile swelling to max width at y=14..15, tapering to base at y=24
                ty = (y - 8.0) / 16.0
                if ty <= 1.0:
                    hw = 7.4 + 3.0 * math.sin(math.pi * (ty ** 0.72)) - 3.8 * (ty ** 2.2)
                    if ty > 0.88:
                        hw *= math.sqrt(max(0.0, 1.0 - ((ty - 0.88) / 0.12) ** 2))
                    if abs(x - bcx) <= hw:
                        bowl_mask.add((x, y))

    for x, y in bowl_mask:
        if is_edge(bowl_mask, x, y):
            set_px(img, x, y, PAL["red"][0])
            continue

        d_rim = ((x - bcx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
        d_cavity = ((x - bcx) / 5.9) ** 2 + ((y - rim_cy) / 2.1) ** 2
        if d_rim <= 1.05 and d_cavity > 0.85 and y <= 12:
            # Fleshy cut rim of the hollow rosehip opening
            if x < bcx + 1 and y >= rim_cy:
                set_px(img, x, y, PAL["red"][5])
            elif x < bcx + 3:
                set_px(img, x, y, PAL["red"][4])
            else:
                set_px(img, x, y, PAL["red"][2])
            continue

        # Plump scarlet rosehip body shading (top-left light + glossy berry sheen)
        nx = (x - bcx) / 9.2
        ny = (y - 15.0) / 8.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = (-0.58 * nx) + (-0.52 * ny) + (0.62 * nz)

        # Extra cast shadow on lower-right behind leaning lid
        behind_lid = ((x - 20.5) / 5.5) ** 2 + ((y - 19.8) / 5.5) ** 2 <= 1.15
        if behind_lid:
            dot -= 0.38

        # Crisp curved berry specular highlight on upper-left belly
        is_gloss = (x in (7, 8) and y in (12, 13, 14)) or (x == 9 and y == 11) or (x == 7 and y == 16)
        if is_gloss:
            set_px(img, x, y, PAL["red"][5])
        elif dot > 0.56:
            set_px(img, x, y, PAL["red"][4])
        elif dot > 0.16:
            set_px(img, x, y, PAL["red"][3])
        elif dot > -0.22:
            set_px(img, x, y, PAL["red"][2])
        else:
            set_px(img, x, y, PAL["red"][1])

    # 4. Mound of sparkling white sugar rising out of the hollow rosehip
    sugar_mask: set[tuple[int, int]] = set()
    for x in range(7, 20):
        u = abs(x - bcx) / 6.2
        if u <= 1.0:
            bump = -0.35 if (x in (11, 13, 15)) else 0.0
            y_top = 2.6 + 5.3 * (u ** 1.55) + bump
            y_bot = rim_cy + 2.15 * math.sqrt(max(0.0, 1.0 - u * u))
            for y in range(2, 12):
                if y_top <= y <= y_bot:
                    sugar_mask.add((x, y))

    for x, y in sugar_mask:
        # Outline against transparent sky with white[0]; blend cleanly inside bowl rim
        touches_empty = any(
            (nx_p < 0 or nx_p >= w or ny_p < 0 or ny_p >= h or img.getpixel((nx_p, ny_p))[3] == 0)
            and (nx_p, ny_p) not in sugar_mask
            for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if touches_empty:
            set_px(img, x, y, PAL["white"][0])
            continue

        sx_n = (x - bcx) / 6.2
        sy_n = (y - 6.8) / 4.5
        s_light = -0.68 * sx_n - 0.45 * sy_n
        sparkle = ((x * 5 + y * 3) % 7 == 0)
        grain_dim = ((x * 3 + y * 7) % 6 == 0)

        if s_light > 0.35:
            col = PAL["white"][6] if not grain_dim else PAL["white"][5]
        elif s_light > 0.0:
            col = PAL["white"][6] if sparkle else PAL["white"][5]
        elif s_light > -0.35:
            col = PAL["white"][5] if sparkle else PAL["white"][4]
        else:
            col = PAL["white"][4] if sparkle else PAL["white"][3]

        # Soft seating crease along the inside of the scarlet rim
        if (x, y + 1) not in sugar_mask and x > bcx + 2:
            col = PAL["white"][2]
        set_px(img, x, y, col)

    # 5. Dark star-tipped lid leaning against the front-right of the bowl on the green leaf
    lcx, lcy = 21.8, 20.2
    tilt = math.radians(-28.0)
    ct, st = math.cos(tilt), math.sin(tilt)
    lid_mask: set[tuple[int, int]] = set()

    for y in range(14, 27):
        for x in range(16, 29):
            dx = x - lcx
            dy = y - lcy
            rx_t = dx * ct - dy * st
            ry_t = dx * st + dy * ct
            # Domed rosehip cap profile (slightly flattened on underside, domed toward viewer-right)
            if (rx_t / 5.4) ** 2 + (ry_t / 4.6) ** 2 <= 1.0:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        if is_edge(lid_mask, x, y):
            set_px(img, x, y, PAL["red"][0])
            continue
        dx = (x - lcx) / 5.4
        dy = (y - lcy) / 4.6
        # Upper-left inner cut edge gleam separating leaning cap from scarlet bowl behind it
        if dx + dy < -0.55:
            set_px(img, x, y, PAL["red"][5])
        elif dx + dy < -0.05:
            set_px(img, x, y, PAL["red"][4])
        elif dx + dy < 0.45:
            set_px(img, x, y, PAL["red"][3])
        else:
            set_px(img, x, y, PAL["red"][2])

    # Dark 5-pointed star calyx tip crowning the outward center of the leaning lid
    scx, scy = 22.4, 20.1
    star_mask: set[tuple[int, int]] = set()
    star_angles = [math.radians(-78 + i * 72) for i in range(5)]

    for y in range(15, 26):
        for x in range(17, 29):
            if (x, y) not in lid_mask and math.hypot(x - scx, y - scy) > 4.4:
                continue
            dx = x - scx
            dy = y - scy
            r = math.hypot(dx, dy)
            if r <= 1.75:
                star_mask.add((x, y))
            elif r <= 4.45:
                ang = math.atan2(dy, dx)
                # Distance to nearest of the 5 star sepal rays
                min_da = min(abs((ang - sa + math.pi) % (2 * math.pi) - math.pi) for sa in star_angles)
                arm_half_w = max(0.18, 0.58 * (1.0 - (r - 1.5) / 3.2))
                if min_da <= arm_half_w / max(1.0, r * 0.48):
                    star_mask.add((x, y))

    # Crisp central stem tip nib protruding 1px at center of dark star
    star_mask.add((23, 19))
    star_mask.add((23, 20))

    for x, y in star_mask:
        r = math.hypot(x - scx, y - scy)
        if is_edge(star_mask, x, y) and r > 1.35:
            set_px(img, x, y, PAL["darkwood"][0])
        elif (x, y) == (22, 19) or (x, y) == (23, 19):
            # Raised star-tip highlight
            set_px(img, x, y, PAL["darkwood"][5])
        elif r <= 1.6:
            set_px(img, x, y, PAL["darkwood"][4] if (x + y) <= 42 else PAL["darkwood"][2])
        else:
            set_px(img, x, y, PAL["darkwood"][3] if (x - scx + y - scy) < 0 else PAL["darkwood"][1])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fairy-violet-fan-sofa (48x32)
# ---------------------------------------------------------------------------
def draw_violet_fan_sofa() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft stepped opaque contact shadow under sofa & root feet
    for y in range(25, 31):
        for x in range(6, 42):
            d_body = ((x - 23.5) / 17.0) ** 2 + ((y - 28.0) / 2.6) ** 2
            d_fl = ((x - 12.0) / 4.5) ** 2 + ((y - 29.2) / 1.7) ** 2
            d_fr = ((x - 35.0) / 4.5) ** 2 + ((y - 29.2) / 1.7) ** 2
            d = min(d_body, d_fl, d_fr)
            if d <= 0.62:
                set_px(img, x, y, PAL["asphalt"][0])
            elif d <= 1.0:
                set_px(img, x, y, PAL["asphalt"][1])

    # 2. Five overlapping violet petals forming the high scalloped back
    # Ordered back-to-front: outer side petals (0, 4), mid petals (1, 3), proud center crown petal (2)
    petal_specs = [
        # (order, ax, ay, angle_deg, length, max_hw, idx)
        (0, 12.5, 19.0, -48.0, 14.2, 5.1, 0),
        (0, 34.5, 19.0, +48.0, 14.2, 5.1, 4),
        (1, 18.0, 17.5, -23.0, 15.6, 5.4, 1),
        (1, 29.0, 17.5, +23.0, 15.6, 5.4, 3),
        (2, 23.5, 16.8, 0.0, 15.8, 5.8, 2),
    ]

    petal_layers: list[tuple[int, float, set[tuple[int, int]], dict[tuple[int, int], tuple[float, float]]]] = []
    union_petals: set[tuple[int, int]] = set()

    for _, ax, ay, ang_deg, length, max_hw, p_idx in petal_specs:
        rad = math.radians(ang_deg)
        # Direction vector pointing upward along petal axis
        ux, uy = math.sin(rad), -math.cos(rad)
        # Perpendicular vector across petal width (rightward)
        px_v, py_v = math.cos(rad), math.sin(rad)

        pmask: set[tuple[int, int]] = set()
        pcoords: dict[tuple[int, int], tuple[float, float]] = {}

        for y in range(1, 22):
            for x in range(2, 46):
                dx = x - ax
                dy = y - ay
                along = dx * ux + dy * uy
                across = dx * px_v + dy * py_v
                if 0.0 <= along <= length:
                    t = along / length
                    # Broad heart-scalloped violet petal shape (narrow base, lush wide rounded top lobe)
                    hw = max_hw * (0.38 + 0.72 * math.sin(math.pi * (t ** 0.62)))
                    if t > 0.72:
                        tip_t = (t - 0.72) / 0.28
                        # Gentle bilobed scallop crown curve
                        scallop_dip = 0.06 * math.cos(math.pi * min(1.0, abs(across) / max(1.0, max_hw * 0.55)))
                        hw *= math.sqrt(max(0.0, 1.0 - (tip_t ** 2))) + max(0.0, scallop_dip * (1.0 - tip_t))
                    if abs(across) <= hw:
                        pmask.add((x, y))
                        pcoords[(x, y)] = (t, across / max(0.1, hw))

        union_petals |= pmask
        petal_layers.append((p_idx, ang_deg, pmask, pcoords))

    # Render overlapping violet petals back-to-front
    drawn_so_far: set[tuple[int, int]] = set()
    for p_idx, ang_deg, pmask, pcoords in petal_layers:
        # Cast 1px overlap shadow onto previously drawn underlying petals
        for (x, y) in pmask:
            for sx, sy in ((x - 1, y), (x + 1, y), (x, y + 1)):
                if (sx, sy) not in pmask and (sx, sy) in drawn_so_far and not is_edge(union_petals, sx, sy):
                    set_px(img, sx, sy, PAL["navy"][1])

        for (x, y), (t, u_across) in pcoords.items():
            if is_edge(union_petals, x, y):
                # Darkest shade of violet ink ramp outlines the violet petals
                set_px(img, x, y, PAL["ink"][0])
                continue
            if is_edge(pmask, x, y):
                # Crisp dark violet overlap crease between overlapping petals
                set_px(img, x, y, PAL["ink"][1])
                continue

            # Top-left lighting across the curved 5-petal fan
            fan_bias = -0.18 * (ang_deg / 48.0)
            across_light = -0.32 * u_across
            height_light = 0.55 * (t - 0.35)
            concave_cup = 0.14 * (u_across ** 2)
            val = fan_bias + across_light + height_light + concave_cup

            # Radiating botanical violet veins near lower-mid petal
            is_vein = (
                0.15 < t < 0.62
                and (abs(u_across) < 0.11 or abs(abs(u_across) - 0.46) < 0.09)
            )

            # Authentic golden wild-violet nectar guide at base of center petal
            if p_idx == 2 and 0.16 <= t <= 0.30 and abs(u_across) <= 0.22:
                set_px(img, x, y, PAL["yellow"][4] if t > 0.22 else PAL["yellow"][3])
                continue

            if t > 0.84 and u_across < 0.15 and p_idx in (0, 1, 2):
                # Pale lilac-violet scalloped upper-left rim sheen
                col = PAL["white"][3] if (t > 0.90 and u_across < -0.1) else PAL["navy"][5]
            elif is_vein:
                col = PAL["ink"][1] if t < 0.35 else PAL["navy"][2]
            elif val > 0.36:
                col = PAL["navy"][5]
            elif val > 0.12:
                col = PAL["navy"][4]
            elif val > -0.14:
                col = PAL["navy"][3]
            elif val > -0.34:
                col = PAL["navy"][2]
            else:
                col = PAL["ink"][1]
            set_px(img, x, y, col)

        drawn_so_far |= pmask

    # 3. Two pale root feet curving out beneath front-left & front-right of sofa
    def draw_pale_root_foot(is_left: bool) -> None:
        foot_mask: set[tuple[int, int]] = set()
        for y in range(24, 31):
            ty = (y - 24.0) / 6.0
            # Curved organic taproot leg sweeping gently outward toward the toe
            if is_left:
                cx_f = 13.8 - 2.6 * (ty ** 1.35)
            else:
                cx_f = 33.2 + 2.6 * (ty ** 1.35)
            hw = 2.5 - 1.1 * (ty ** 1.5)
            for x in range(7, 41):
                if abs(x - cx_f) <= hw:
                    foot_mask.add((x, y))
        # Secondary small rootlet spur on inner ankle
        spur_pts = [(14, 28), (15, 28), (14, 29)] if is_left else [(33, 28), (32, 28), (33, 29)]
        for sp in spur_pts:
            foot_mask.add(sp)

        for x, y in foot_mask:
            if is_edge(foot_mask, x, y):
                set_px(img, x, y, PAL["cream"][0])
                continue
            ty = (y - 24.0) / 6.0
            cx_f = (13.8 - 2.6 * (ty ** 1.35)) if is_left else (33.2 + 2.6 * (ty ** 1.35))
            rel_x = x - cx_f
            if y <= 25:
                # Tucked shadow directly beneath overhanging moss sofa apron
                set_px(img, x, y, PAL["cream"][2])
            elif rel_x <= -0.3:
                set_px(img, x, y, PAL["cream"][6] if is_left else PAL["cream"][5])
            elif rel_x <= 0.6:
                set_px(img, x, y, PAL["cream"][4])
            else:
                set_px(img, x, y, PAL["cream"][2])

    draw_pale_root_foot(True)
    draw_pale_root_foot(False)

    # 4. Curved moss sofa body: broad green seat cushion (top plane), front apron, and rolled moss bolsters
    sofa_mask: set[tuple[int, int]] = set()
    seat_top_mask: set[tuple[int, int]] = set()
    bolster_l_mask: set[tuple[int, int]] = set()
    bolster_r_mask: set[tuple[int, int]] = set()

    # Broad curved green seat + front moss skirt
    for x in range(8, 40):
        nx = (x - 23.5) / 15.5
        # Concave back seam hugging the 5-petal fan; convex front curve facing viewer
        y_back = 14.2 + 1.8 * (nx ** 2)
        y_seat_front = 21.4 - 1.1 * (nx ** 2)
        # Mossy scalloped bottom apron skirt
        tuft = 0.45 * math.sin(x * 1.3)
        y_apron_bot = 25.6 - 0.9 * (nx ** 2) + tuft

        for y in range(13, 27):
            if y_back <= y <= y_apron_bot:
                sofa_mask.add((x, y))
                if y <= y_seat_front:
                    seat_top_mask.add((x, y))

    # Rolled curved mossy side bolsters / armrests cradling the broad green seat
    for y in range(13, 26):
        for x in range(5, 13):
            ty = (y - 19.2) / 5.4
            cx_b = 8.4 + 0.5 * ty
            rx_b = 3.1 - 0.4 * max(0.0, ty)
            if ((x - cx_b) / rx_b) ** 2 + (ty ** 2) <= 1.0:
                bolster_l_mask.add((x, y))
                sofa_mask.add((x, y))
        for x in range(35, 43):
            ty = (y - 19.2) / 5.4
            cx_b = 38.6 - 0.5 * ty
            rx_b = 3.1 - 0.4 * max(0.0, ty)
            if ((x - cx_b) / rx_b) ** 2 + (ty ** 2) <= 1.0:
                bolster_r_mask.add((x, y))
                sofa_mask.add((x, y))

    for x, y in sofa_mask:
        if is_edge(sofa_mask, x, y):
            set_px(img, x, y, PAL["moss"][0])
            continue

        in_bl = (x, y) in bolster_l_mask
        in_br = (x, y) in bolster_r_mask

        if in_bl or in_br:
            cx_b = 8.4 if in_bl else 38.6
            # Inner seam separating rolled bolster from broad green seat cushion
            if (in_bl and (x + 1, y) not in bolster_l_mask and (x + 1, y) in sofa_mask) or (
                in_br and (x - 1, y) not in bolster_r_mask and (x - 1, y) in sofa_mask
            ):
                set_px(img, x, y, PAL["moss"][1])
                continue

            bx_n = (x - cx_b) / 3.0
            by_n = (y - 18.8) / 5.2
            b_light = -0.62 * bx_n - 0.58 * by_n + (0.15 if in_bl else -0.12)
            tuft_hi = ((x * 3 + y * 2) % 5 == 0)
            if b_light > 0.45:
                set_px(img, x, y, PAL["moss"][5] if tuft_hi else PAL["moss"][4])
            elif b_light > 0.05:
                set_px(img, x, y, PAL["moss"][4] if tuft_hi else PAL["moss"][3])
            elif b_light > -0.35:
                set_px(img, x, y, PAL["moss"][2])
            else:
                set_px(img, x, y, PAL["moss"][1])
            continue

        nx = (x - 23.5) / 15.5
        y_back = 14.2 + 1.8 * (nx ** 2)
        y_seat_front = 21.4 - 1.1 * (nx ** 2)

        if (x, y) in seat_top_mask:
            # Broad green seat top plane (clearly visible lush 3/4 top cushion!)
            seat_t = (y - y_back) / max(1.0, y_seat_front - y_back)
            dapple = ((x * 5 + y * 3) % 7 == 0)
            dapple_deep = ((x * 2 + y * 5) % 8 == 0)

            if seat_t < 0.20:
                # Recessed crease where violet petals meet the moss seat cushion
                set_px(img, x, y, PAL["foliage"][2] if x < 26 else PAL["moss"][1])
            elif seat_t > 0.82:
                # Rounded plush front lip highlight of the broad green seat cushion
                if x < 22:
                    set_px(img, x, y, PAL["moss"][5] if not dapple_deep else PAL["moss"][4])
                elif x < 31:
                    set_px(img, x, y, PAL["moss"][4])
                else:
                    set_px(img, x, y, PAL["moss"][3])
            else:
                # Rich vibrant green cushion plane (foliage + lawn + moss harmony)
                if x < 20:
                    col = PAL["foliage"][5] if dapple else (PAL["lawn"][4] if not dapple_deep else PAL["foliage"][4])
                elif x < 30:
                    col = PAL["moss"][4] if dapple else (PAL["foliage"][4] if not dapple_deep else PAL["foliage"][3])
                else:
                    col = PAL["foliage"][4] if dapple else PAL["foliage"][3]
                set_px(img, x, y, col)
        else:
            # Vertical curved front face / moss sofa apron below seat cushion
            apron_dy = y - y_seat_front
            tuft_dot = ((x + y * 2) % 4 == 0)
            if apron_dy <= 1.15:
                # Undercut shadow right beneath overhanging seat cushion roll
                set_px(img, x, y, PAL["moss"][1] if x < 26 else PAL["foliage"][1])
            elif x < 22:
                set_px(img, x, y, PAL["moss"][3] if (tuft_dot and apron_dy < 2.6) else PAL["moss"][2])
            elif x < 31:
                set_px(img, x, y, PAL["moss"][2] if not tuft_dot else PAL["moss"][1])
            else:
                set_px(img, x, y, PAL["moss"][1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-fairy-daisy-parade-float", (48, 32), draw_daisy_parade_float()),
        ("fa-fairy-rosehip-sugar-bowl", (32, 32), draw_rosehip_sugar_bowl()),
        ("fa-fairy-violet-fan-sofa", (48, 32), draw_violet_fan_sofa()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_image(image, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(save_path, format="PNG")


if __name__ == "__main__":
    main()