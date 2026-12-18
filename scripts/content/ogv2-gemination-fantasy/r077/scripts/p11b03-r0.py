import math
import os
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}

MAT_NONE = 0
MAT_CUSHION = 1
MAT_STRAW = 2

# Beehive-stacked straw rope coils (from top under cushion down to base): (Z_center, R_major, r_tube)
COILS = [
    (13.85, 8.40, 2.22),  # Coil 1 (top straw ring under cushion)
    (10.00, 9.45, 2.26),  # Coil 2 (upper-middle swell)
    (6.10, 10.25, 2.30),  # Coil 3 (widest beehive belly)
    (2.25, 9.50, 2.25),   # Coil 4 (solid tucked bottom ring)
]

CUSH_Z_MID = 17.45
CUSH_HZ = 1.50
CUSH_R = 10.00
CUSH_BEV = 0.75


def eval_scene(x: float, y: float, z: float) -> tuple[float, int, int]:
    rho = math.hypot(x, y)

    # Flat-topped beveled seat cushion
    dx_c = rho - (CUSH_R - CUSH_BEV)
    dz_c = abs(z - CUSH_Z_MID) - (CUSH_HZ - CUSH_BEV)
    d_cush = math.hypot(max(dx_c, 0.0), max(dz_c, 0.0)) + min(max(dx_c, dz_c), 0.0) - CUSH_BEV

    # Stacked coiled straw tori + solid interior core
    d_straw = 1e9
    best_coil = 0
    for idx, (zc, rc, rt) in enumerate(COILS):
        d_i = math.hypot(rho - rc, z - zc) - rt
        if d_i < d_straw:
            d_straw = d_i
            best_coil = idx

    # Solid core ensures the stool body is 100% solid all around with zero gaps
    d_core = max(rho - 7.4, abs(z - 8.5) - 7.2)
    if d_core < d_straw:
        d_straw = d_core
        best_coil = min(range(len(COILS)), key=lambda idx: abs(z - COILS[idx][0]))

    if d_cush <= d_straw:
        return (d_cush, MAT_CUSHION, -1)
    return (d_straw, MAT_STRAW, best_coil)


def scene_normal(x: float, y: float, z: float) -> tuple[float, float, float]:
    eps = 0.04
    gx = eval_scene(x + eps, y, z)[0] - eval_scene(x - eps, y, z)[0]
    gy = eval_scene(x, y + eps, z)[0] - eval_scene(x, y - eps, z)[0]
    gz = eval_scene(x, y, z + eps)[0] - eval_scene(x, y, z - eps)[0]
    length = math.hypot(gx, math.hypot(gy, gz))
    if length < 1e-9:
        return (0.0, 0.0, 1.0)
    return (gx / length, gy / length, gz / length)


def draw_beehive_stool() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px_access = img.load()

    cx = 15.0
    cy_floor = 24.1
    alpha = math.radians(25.0)
    cos_a = math.cos(alpha)
    sin_a = math.sin(alpha)

    hit_mat = [[MAT_NONE] * w for _ in range(h)]
    hit_coil = [[-1] * w for _ in range(h)]
    hit_pos = [[(0.0, 0.0, 0.0)] * w for _ in range(h)]
    hit_norm = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

    # 1. Orthographic 3/4 top-down raycast across 32x32 grid
    for py in range(h):
        u = py - cy_floor
        for px in range(w):
            x = px - cx
            if abs(x) > 13.5:
                continue
            t_prev = 25.0
            t = 25.0
            dt = 0.25
            found = False
            while t >= -16.0:
                y = u * sin_a + t * cos_a
                z = -u * cos_a + t * sin_a
                d, _, _ = eval_scene(x, y, z)
                if d <= 0.0:
                    found = True
                    break
                t_prev = t
                t -= dt

            if found:
                lo, hi = t, t_prev
                for _ in range(7):
                    mid = 0.5 * (lo + hi)
                    ym = u * sin_a + mid * cos_a
                    zm = -u * cos_a + mid * sin_a
                    if eval_scene(x, ym, zm)[0] <= 0.0:
                        lo = mid
                    else:
                        hi = mid
                t_hit = lo
                yh = u * sin_a + t_hit * cos_a
                zh = -u * cos_a + t_hit * sin_a
                _, mat_id, coil_idx = eval_scene(x, yh, zh)
                hit_mat[py][px] = mat_id
                hit_coil[py][px] = coil_idx
                hit_pos[py][px] = (x, yh, zh)
                hit_norm[py][px] = scene_normal(x, yh, zh)

    # 2. Opaque contact shadow on floor plane (Z = 0), offset slightly down-right
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    for py in range(22, h):
        u = py - cy_floor
        y_ground = u / sin_a
        for px in range(w):
            if hit_mat[py][px] != MAT_NONE:
                continue
            x_ground = px - cx
            dx_s = (x_ground - 0.85) / 11.4
            dy_s = (y_ground - 1.15) / 11.6
            dist_s = math.hypot(dx_s, dy_s)
            if dist_s <= 0.90:
                px_access[px, py] = (*ink[0], 255)
            elif dist_s <= 1.00:
                px_access[px, py] = (*pavement[0], 255)

    # Light direction from top-left-front
    lx, ly, lz = -0.60, 0.44, 0.67
    l_len = math.hypot(lx, math.hypot(ly, lz))
    lx, ly, lz = lx / l_len, ly / l_len, lz / l_len

    straw = PAL["straw"]
    midori = PAL["midori"]
    cush_z_top = CUSH_Z_MID + CUSH_HZ
    tuft_px = int(round(cx))
    tuft_py = int(round(cy_floor - cush_z_top * cos_a))

    tuft_pixels = {
        (0, 0): midori[2],
        (-1, 0): midori[3],
        (0, -1): midori[3],
        (1, 0): midori[6],
        (0, 1): midori[6],
        (-2, -1): midori[4],
        (2, -1): midori[4],
        (-2, 1): midori[4],
        (2, 1): midori[4],
    }

    # 3. Shade materials & apply per-material ramp outlines
    for py in range(h):
        for px in range(w):
            mat = hit_mat[py][px]
            if mat == MAT_NONE:
                continue

            # Check 4-neighbors for exterior silhouette
            is_ext_outline = False
            for nx_p, ny_p in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if not (0 <= nx_p < w and 0 <= ny_p < h) or hit_mat[ny_p][nx_p] == MAT_NONE:
                    is_ext_outline = True
                    break

            x, y, z = hit_pos[py][px]
            nx, ny, nz = hit_norm[py][px]
            ndotl = max(0.0, nx * lx + ny * ly + nz * lz)
            rho = math.hypot(x, y)

            if mat == MAT_CUSHION:
                # Outline cushion material in darkest shade of its own ramp
                touches_straw_below = (py + 1 < h and hit_mat[py + 1][px] == MAT_STRAW)
                if is_ext_outline or touches_straw_below:
                    px_access[px, py] = (*midori[0], 255)
                    continue

                rel = (px - tuft_px, py - tuft_py)
                if rel in tuft_pixels:
                    px_access[px, py] = (*tuft_pixels[rel], 255)
                    continue

                rho_norm = rho / 9.25
                if z >= cush_z_top - 0.55 and rho_norm <= 0.99:
                    # Raised piped welt border around the flat top plane
                    if rho_norm >= 0.81:
                        lit_rim = (-0.70 * x - 0.55 * y) / 9.25
                        if y > 1.0 and -6.5 <= x <= -1.5:
                            col = midori[7]
                        elif lit_rim > -0.15:
                            col = midori[6]
                        else:
                            col = midori[4]
                    else:
                        # Flat horizontal cushioned top plane
                        g = (-0.65 * x - 0.55 * y) / 9.0
                        if g > 0.34:
                            col = midori[6]
                        elif g >= -0.36:
                            col = midori[5]
                        else:
                            col = midori[4]
                else:
                    # Plump front/side upholstery band of the cushion
                    side_val = 0.55 * ndotl + 0.30 * (-x / 10.0)
                    if side_val >= 0.58:
                        col = midori[5]
                    elif side_val >= 0.38:
                        col = midori[4]
                    elif side_val >= 0.20:
                        col = midori[3]
                    elif side_val >= 0.04:
                        col = midori[2]
                    else:
                        col = midori[1]

                px_access[px, py] = (*col, 255)

            elif mat == MAT_STRAW:
                if is_ext_outline:
                    px_access[px, py] = (*straw[0], 255)
                    continue

                c_idx = hit_coil[py][px]
                zc, rc, rt = COILS[c_idx]

                # Crisp 1px inter-coil groove separating the 4 stacked beehive coils
                is_coil_groove = (
                    py + 1 < h
                    and hit_mat[py + 1][px] == MAT_STRAW
                    and hit_coil[py + 1][px] > c_idx
                )
                if is_coil_groove:
                    col = straw[1] if x < -2.5 else straw[0]
                    px_access[px, py] = (*col, 255)
                    continue

                is_upper_ridge = (
                    py - 1 >= 0
                    and hit_mat[py - 1][px] == MAT_STRAW
                    and hit_coil[py - 1][px] < c_idx
                )
                under_cushion = (py - 1 >= 0 and hit_mat[py - 1][px] == MAT_CUSHION)

                phi = math.atan2(y, x)
                theta = math.atan2(z - zc, rho - rc)

                # Helical diagonal rope-twist texture along each golden straw coil
                twist_phase = 13.0 * phi - 2.2 * ((z - zc) / rt) + c_idx * 1.7
                twist = 0.13 * math.sin(twist_phase)

                ridge_boost = 0.14 if is_upper_ridge else 0.0
                cush_shadow = 0.16 if under_cushion else 0.0
                horiz_light = -x / 12.5

                val = (
                    0.56 * ndotl
                    + 0.24 * horiz_light
                    + 0.12 * math.sin(theta)
                    + twist
                    + ridge_boost
                    - cush_shadow
                )

                if val >= 0.72:
                    col = straw[5]
                elif val >= 0.50:
                    col = straw[4]
                elif val >= 0.28:
                    col = straw[3]
                elif val >= 0.08:
                    col = straw[2]
                else:
                    col = straw[1]

                px_access[px, py] = (*col, 255)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                    )
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_beehive_stool()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-library-beehive-stool.png"), format="PNG")


if __name__ == "__main__":
    main()