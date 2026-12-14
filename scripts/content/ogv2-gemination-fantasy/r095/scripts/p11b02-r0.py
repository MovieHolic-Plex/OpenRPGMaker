import math
import os
import sys
from PIL import Image

PALETTE = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def profile_radius_and_material(s):
    """3D surface-of-revolution radius R(s) and material along axis s in [0, 24.2]."""
    if s < 0.0 or s > 24.2:
        return -1.0, ""

    if s < 11.8:
        if s <= 8.4:
            t = s / 8.4
            r = 4.95 + 0.30 * (1.0 - t) + 2.40 * ((1.0 - t) ** 2.6)
            if s < 1.45:
                arg = 1.0 - ((s - 0.70) / 0.75) ** 2
                if arg > 0.0:
                    r += 0.85 * math.sqrt(arg)
            if 6.8 <= s <= 8.0:
                r += 0.30 * math.sin(math.pi * (s - 6.8) / 1.2)
        else:
            u = (s - 8.4) / 3.4
            arg = max(0.0, 1.0 - (u ** 1.85))
            r = 2.05 + (4.95 - 2.05) * math.sqrt(arg)
        return r, "brass"

    if s < 13.3:
        u = (s - 12.55) / 0.75
        arg = max(0.0, 1.0 - u * u)
        r = 1.95 + 0.55 * math.sqrt(arg)
        return r, "ferrule"

    if s < 15.2:
        u = (s - 13.3) / 1.9
        r = 1.85 + 1.15 * (u * u * (3.0 - 2.0 * u))
        return r, "wood"

    if s < 20.6:
        u = (s - 17.9) / 2.7
        r = 3.05 - 0.45 * (u * u)
        return r, "wood"

    if s < 21.6:
        u = (s - 21.1) / 0.5
        r = 2.60 - 0.35 * (1.0 - u * u)
        return r, "wood"

    u = (s - 21.6) / 2.6
    arg = max(0.0, 1.0 - (u ** 1.8))
    r = 2.65 * math.sqrt(arg)
    return r, "wood"


def render_boulder_layer(outer_poly, top_poly, left_x, right_x, mid_y, bevel_pts, crack_pts):
    """Build a 32x32 RGBA dict for a faceted 3/4 top-down grey slate boulder."""
    grey = RAMPS["ibushi"]
    mask = set()
    for y in range(32):
        for x in range(32):
            if point_in_poly(x + 0.5, y + 0.5, outer_poly):
                mask.add((x, y))

    top_mask = set()
    for (x, y) in mask:
        if point_in_poly(x + 0.5, y + 0.5, top_poly):
            top_mask.add((x, y))

    pixels = {}
    for (x, y) in mask:
        if (x, y) in top_mask:
            if x <= left_x + 2 and (x, y - 1) not in top_mask:
                pixels[(x, y)] = grey[6]
            elif x >= right_x:
                pixels[(x, y)] = grey[4]
            else:
                pixels[(x, y)] = grey[5]
        else:
            if x <= left_x:
                pixels[(x, y)] = grey[4] if y <= mid_y else grey[3]
            elif x < right_x:
                pixels[(x, y)] = grey[3] if y <= mid_y + 1 else grey[2]
            else:
                pixels[(x, y)] = grey[2] if y <= mid_y - 1 else grey[1]

    # Sunlit bevel ridge where top plane meets the front cliff face
    for (x, y) in top_mask:
        if (x, y + 1) in mask and (x, y + 1) not in top_mask and x < right_x:
            pixels[(x, y)] = grey[6]

    for (x, y) in bevel_pts:
        if (x, y) in mask:
            pixels[(x, y)] = grey[6]

    for (x, y, shade_idx) in crack_pts:
        if (x, y) in mask:
            pixels[(x, y)] = grey[shade_idx]

    # 1px material-colored outline (ibushi[0], never #000000)
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            pixels[(x, y)] = grey[0]

    return pixels, mask


def render_bell_and_handle():
    """Raycast the 3D giant brass handbell (opening facing away) and wooden handle."""
    brass = RAMPS["yellow"]
    wood = RAMPS["wood"]

    # Screen origin of mouth center and 33-deg up-right axis
    mx, my = 9.8, 18.0
    ang = math.radians(-33.0)
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux

    # Tilt away from camera so opening normal (-U) has negative camera dot product
    phi = math.radians(23.0)
    cphi, sphi = math.cos(phi), math.sin(phi)

    # Top-left directional light in screen+camera space
    lx, ly, lz = -0.52, -0.62, 0.59
    l_len = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_len, ly / l_len, lz / l_len

    def implicit_f(u_scr, v_scr, z_cam):
        s = u_scr * cphi + z_cam * sphi
        r, _ = profile_radius_and_material(s)
        if r < 0.0:
            return -100.0
        perp_u = z_cam * cphi - u_scr * sphi
        return r * r - (perp_u * perp_u + v_scr * v_scr)

    hits = {}
    for py in range(32):
        for px in range(32):
            dx = (px + 0.5) - mx
            dy = (py + 0.5) - my
            u_scr = dx * ux + dy * uy
            v_scr = dx * vx + dy * vy

            if abs(v_scr) > 9.5 or u_scr < -5.0 or u_scr > 24.5:
                continue

            z = 22.0
            dz = 0.06
            hit_z = None
            prev_z = z
            while z >= -14.0:
                val = implicit_f(u_scr, v_scr, z)
                if val >= 0.0:
                    lo, hi = z, prev_z
                    for _ in range(10):
                        mid = 0.5 * (lo + hi)
                        if implicit_f(u_scr, v_scr, mid) >= 0.0:
                            lo = mid
                        else:
                            hi = mid
                    hit_z = lo
                    break
                prev_z = z
                z -= dz

            if hit_z is not None:
                s = u_scr * cphi + hit_z * sphi
                _, mat = profile_radius_and_material(s)
                if mat:
                    hits[(px, py)] = (u_scr, v_scr, hit_z, s, mat)

    pixels = {}
    eps = 0.03
    for (px, py), (u_scr, v_scr, hz, s, mat) in hits.items():
        # Outward normal = gradient of (-implicit_f)
        gu = implicit_f(u_scr - eps, v_scr, hz) - implicit_f(u_scr + eps, v_scr, hz)
        gv = implicit_f(u_scr, v_scr - eps, hz) - implicit_f(u_scr, v_scr + eps, hz)
        gz = implicit_f(u_scr, v_scr, hz - eps) - implicit_f(u_scr, v_scr, hz + eps)
        n_len = math.sqrt(gu * gu + gv * gv + gz * gz)
        if n_len < 1e-9:
            nx, ny, nz = 0.0, 0.0, 1.0
        else:
            gu, gv, gz = gu / n_len, gv / n_len, gz / n_len
            nx = gu * ux + gv * vx
            ny = gu * uy + gv * vy
            nz = gz

        ndotl = nx * lx + ny * ly + nz * lz

        if mat in ("brass", "ferrule"):
            if ndotl > 0.87:
                idx = 4
            elif ndotl > 0.36:
                idx = 3
            elif ndotl > -0.14:
                idx = 2
            else:
                idx = 1

            # Metallic specular glints along upper-left lit ridge
            if ndotl > 0.945 and (0.35 <= s <= 1.15 or 4.0 <= s <= 9.8 or 12.1 <= s <= 13.0):
                idx = 5

            # Crisp convex rim bead & decorative shoulder moulding band (proving outside view)
            if mat == "brass":
                if 0.30 <= s <= 1.10 and ndotl > 0.05:
                    idx = min(5, idx + 1 if ndotl > 0.78 else idx)
                elif 1.38 <= s <= 2.02:
                    idx = max(1, idx - 1)
                elif 7.05 <= s <= 7.72 and ndotl > -0.05:
                    idx = min(5, idx + 1)
                elif 7.75 < s <= 8.28:
                    idx = max(1, idx - 1)
                elif 11.45 <= s < 11.8:
                    idx = max(1, idx - 1)

            pixels[(px, py)] = brass[idx]
        else:
            if ndotl > 0.90 and (16.2 <= s <= 19.4 or 22.0 <= s <= 23.2):
                idx = 6
            elif ndotl > 0.62:
                idx = 5
            elif ndotl > 0.22:
                idx = 4
            elif ndotl > -0.18:
                idx = 3
            elif ndotl > -0.52:
                idx = 2
            else:
                idx = 1

            # Subtle lathe-turned pommel groove & collar shadow seam
            if 20.7 <= s <= 21.45:
                idx = max(1, idx - 1)
            if s < 13.85:
                idx = min(idx, 2)

            pixels[(px, py)] = wood[idx]

    # Material-locked 1px silhouette outlines
    all_mask = set(hits.keys())
    for (px, py), (_, _, _, _, mat) in hits.items():
        is_edge = (
            (px - 1, py) not in all_mask
            or (px + 1, py) not in all_mask
            or (px, py - 1) not in all_mask
            or (px, py + 1) not in all_mask
        )
        if is_edge:
            if mat == "wood":
                pixels[(px, py)] = wood[0]
            else:
                pixels[(px, py)] = brass[0]
        elif mat == "wood":
            # Clean dark wood seam where handle enters brass collar
            for nx_p, ny_p in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if (nx_p, ny_p) in hits and hits[(nx_p, ny_p)][4] != "wood":
                    pixels[(px, py)] = wood[1]
                    break

    return pixels, all_mask


def draw_buried_giant_handbell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px_access = img.load()

    asphalt = RAMPS["asphalt"]
    grey = RAMPS["ibushi"]

    # 1. Back-left grey boulder (Boulder A)
    boulder_a_outer = [
        (4.0, 2.0), (11.2, 2.0), (14.4, 4.0), (15.2, 8.0), (15.0, 13.0),
        (7.0, 15.0), (2.0, 15.8), (1.0, 13.2), (1.0, 5.8),
    ]
    boulder_a_top = [
        (4.0, 2.8), (11.0, 2.8), (13.6, 4.5), (12.6, 7.2), (6.5, 7.6), (2.2, 6.2), (2.4, 4.2),
    ]
    boulder_a_cracks = [
        (7, 8, 1), (8, 9, 1), (8, 10, 2), (3, 10, 2), (4, 11, 2),
    ]
    boulder_a_px, boulder_a_mask = render_boulder_layer(
        boulder_a_outer, boulder_a_top, left_x=6, right_x=11, mid_y=11,
        bevel_pts=[(3, 6), (4, 6), (5, 7)], crack_pts=boulder_a_cracks,
    )

    # 2. Giant brass handbell + wooden handle (wedged in middle)
    bell_px, bell_mask = render_bell_and_handle()

    # 3. Front-right grey boulder (Boulder B, pinching the bell's lower-right waist)
    boulder_b_outer = [
        (19.0, 15.0), (26.0, 15.0), (29.4, 17.0), (30.1, 21.0), (29.8, 25.8),
        (27.4, 28.0), (19.0, 28.0), (17.8, 25.5), (17.6, 22.8), (16.1, 20.2), (16.2, 17.6),
    ]
    boulder_b_top = [
        (19.0, 15.8), (25.8, 15.8), (28.4, 17.5), (27.2, 20.2), (21.5, 20.6),
        (17.0, 19.5), (17.0, 17.6),
    ]
    boulder_b_cracks = [
        (22, 22, 1), (23, 23, 1), (23, 24, 1), (24, 25, 2), (19, 23, 2), (20, 24, 2),
    ]
    boulder_b_px, boulder_b_mask = render_boulder_layer(
        boulder_b_outer, boulder_b_top, left_x=21, right_x=26, mid_y=23,
        bevel_pts=[(18, 19), (19, 20), (20, 20)], crack_pts=boulder_b_cracks,
    )

    # 4. Opaque contact shadow beneath boulders and resting lower rim of the giant bell
    combined_ground_mask = boulder_a_mask | bell_mask | boulder_b_mask
    for x in range(2, 30):
        # Under Boulder A's exposed left foot
        if x <= 5:
            ys = [y for y in range(10, 18) if (x, y) in boulder_a_mask]
            if ys:
                by = max(ys)
                if by + 1 < 32 and (x, by + 1) not in combined_ground_mask:
                    px_access[x, by + 1] = asphalt[0]

        # Under the resting belly and flared lower rim of the brass bell
        if 5 <= x <= 18:
            ys = [y for y in range(16, 28) if (x, y) in bell_mask]
            if ys:
                by = max(ys)
                if by >= 19:
                    if by + 1 < 32:
                        px_access[x, by + 1] = asphalt[0]
                    if by + 2 < 32 and 8 <= x <= 16:
                        px_access[x, by + 2] = asphalt[1]

        # Under Boulder B's base
        if 17 <= x <= 29:
            ys = [y for y in range(20, 30) if (x, y) in boulder_b_mask]
            if ys:
                by = max(ys)
                if by + 1 < 32:
                    px_access[x, by + 1] = asphalt[0]
                if by + 2 < 30 and 20 <= x <= 26:
                    px_access[x, by + 2] = asphalt[1]

    # Small dark wedged pocket between bell's lower flare and Boulder B
    for sx, sy, col in (
        (16, 23, asphalt[0]), (16, 24, asphalt[0]), (17, 24, asphalt[0]),
        (16, 25, asphalt[0]), (17, 25, asphalt[0]), (17, 26, asphalt[1]),
    ):
        px_access[sx, sy] = col

    # Composite Layer 1: Boulder A (with subtle contact darkening right behind bell rim)
    for (x, y), col in boulder_a_px.items():
        if col != grey[0]:
            near_bell = any(
                (x + dx, y + dy) in bell_mask
                for dx in (-1, 0, 1)
                for dy in (-1, 0, 1)
            )
            if near_bell and y >= 8:
                col = grey[2] if col in (grey[4], grey[5], grey[6]) else grey[1]
        px_access[x, y] = col

    # Composite Layer 2: Giant Brass Handbell & Wooden Handle
    for (x, y), col in bell_px.items():
        px_access[x, y] = col

    # Composite Layer 3: Boulder B (wedging front-right flank)
    for (x, y), col in boulder_b_px.items():
        px_access[x, y] = col

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_buried_giant_handbell()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-buried-giant-handbell.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()