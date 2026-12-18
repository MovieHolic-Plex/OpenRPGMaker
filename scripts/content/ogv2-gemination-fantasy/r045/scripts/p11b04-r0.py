import math
import os
import sys
from PIL import Image, ImageDraw

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2e2"],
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
# Correct exact hex from palette spec for coolwhite[-1]
PALETTE["coolwhite"][-1] = "#eef2f2"


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def draw_moonbite_cushion() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    crm = [hex_to_rgba(c) for c in PALETTE["cream"]]
    nvy = [hex_to_rgba(c) for c in PALETTE["navy"]]
    pav = [hex_to_rgba(c) for c in PALETTE["pavement"]]

    # 3/4 top-down orthographic cushion parameters
    cx = 15.3
    cy_base = 9.95
    ky = 0.33
    radius = 12.75
    z_edge = 4.7
    z_dome = 0.85

    # Crescent bite cylinder taken out of the front-right side
    alpha_rad = math.radians(27.0)
    bite_dist = 1.05 * radius
    bx = bite_dist * math.cos(alpha_rad)
    by = bite_dist * math.sin(alpha_rad)
    rb_base = 0.64 * radius

    mat = [[None for _ in range(w)] for _ in range(h)]
    hit_info = [[None for _ in range(w)] for _ in range(h)]

    for py in range(h):
        for px in range(w):
            x3 = float(px) - cx
            if abs(x3) > radius * 1.06:
                continue

            # March ray from highest possible Z downward (larger Z is closer to camera)
            z = z_edge + z_dome + 0.2
            dz = 0.025
            while z >= 0.0:
                y3 = (float(py) + z - cy_base) / ky
                r_norm = math.hypot(x3, y3) / radius

                # Plump bolster bulge and rounded base tuck
                t_mid = (z - 2.35) / 2.35
                bulge = 1.0 + 0.038 * max(0.0, 1.0 - t_mid * t_mid)

                if r_norm <= bulge:
                    r_clamped = min(1.0, r_norm)
                    z_top = z_edge + z_dome * (1.0 - r_clamped * r_clamped)
                    z_bot = 0.28 * max(0.0, (r_norm - 0.86) / 0.18) ** 2

                    if z_bot <= z <= z_top:
                        # Check crescent bite cylinder with slight stuffed fabric puff
                        rb = rb_base - 0.16 * max(0.0, 1.0 - t_mid * t_mid)
                        d_bite = math.hypot(x3 - bx, y3 - by)

                        if d_bite >= rb:
                            # Classify surface: lining cut wall vs top plane vs front/side bolster
                            if d_bite <= rb + 0.34 and z < z_top - 0.20:
                                kind = "lining"
                            elif z >= z_top - 0.38 and r_norm <= 0.965:
                                kind = "top"
                            else:
                                kind = "side"

                            mat[py][px] = kind
                            hit_info[py][px] = (x3, y3, z, z_top, z_bot, r_norm, d_bite - rb)
                            break
                z -= dz

    # Clean any single-neighbor silhouette burrs
    for _ in range(2):
        to_clear = []
        for py in range(h):
            for px in range(w):
                if mat[py][px] is None:
                    continue
                nbrs = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + dx, py + dy
                    if 0 <= nx < w and 0 <= ny < h and mat[ny][nx] is not None:
                        nbrs += 1
                if nbrs <= 1:
                    to_clear.append((px, py))
        for px, py in to_clear:
            mat[py][px] = None
            hit_info[py][px] = None

    # Helper checks for neighborhood relationships
    def has_outside_4(px: int, py: int) -> bool:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = px + dx, py + dy
            if not (0 <= nx < w and 0 <= ny < h) or mat[ny][nx] is None:
                return True
        return False

    def touches_kind_8(px: int, py: int, target: str) -> bool:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = px + dx, py + dy
                if 0 <= nx < w and 0 <= ny < h and mat[ny][nx] == target:
                    return True
        return False

    # Shade cushion pixels
    for py in range(h):
        for px in range(w):
            kind = mat[py][px]
            if kind is None:
                continue

            x3, y3, z, z_top, z_bot, r_norm, cut_margin = hit_info[py][px]
            is_outer = has_outside_4(px, py)
            near_lining = touches_kind_8(px, py, "lining")

            if kind == "lining":
                # Midnight-blue lining inside crescent bite; no dark marks along top cut
                is_bottom_edge = (py + 1 >= h) or (mat[py + 1][px] is None)
                is_right_edge = (px + 1 >= w) or (mat[py][px + 1] is None)
                touches_yellow = touches_kind_8(px, py, "top") or touches_kind_8(px, py, "side")

                t_h = (z - z_bot) / max(0.5, (z_top - z_bot))
                # Angle inside concave cut relative to bite center
                ang_b = math.atan2(y3 - by, x3 - bx)  # around pi to -pi/2
                swell = math.cos(ang_b + 2.35)

                if is_bottom_edge and not touches_yellow:
                    color = nvy[0]
                elif is_bottom_edge and touches_yellow:
                    color = nvy[1]
                elif is_right_edge and not touches_yellow and py >= 6:
                    color = nvy[1]
                else:
                    if t_h > 0.72:
                        color = nvy[4] if swell > 0.15 else nvy[3]
                    elif t_h > 0.40:
                        color = nvy[3] if swell > -0.10 else nvy[2]
                    elif t_h > 0.18:
                        color = nvy[2] if swell > 0.10 else nvy[1]
                    else:
                        color = nvy[1]

                    # Keep cut boundary softly lit blue with zero dark marks along cut
                    if touches_yellow and py <= 8 and color in (nvy[0], nvy[1]):
                        color = nvy[3] if px <= 25 else nvy[2]

                draw.point((px, py), fill=color)

            elif kind == "top":
                if is_outer and not near_lining:
                    # Top-left lit outer edge uses warm yellow[1], lower/right uses yellow[0]
                    if (px - cx) * 0.6 + (py - 5.0) < -1.2:
                        color = yel[1]
                    else:
                        color = yel[0]
                elif is_outer and near_lining:
                    # Outer tip of horn next to cut: warm golden midtone, no dark mark
                    color = yel[3]
                else:
                    # Top-left light gradient across domed pale yellow velvet surface
                    light = (-0.65 * (x3 / radius) - 0.75 * (y3 / radius))
                    if light > 0.42:
                        color = crm[6]
                    elif light > 0.22:
                        color = crm[5]
                    elif light > -0.34:
                        color = yel[5]
                    else:
                        color = yel[4]

                    # Soft stitched edges inset along uncut perimeter (kept well clear of cut)
                    if 0.77 <= r_norm <= 0.93 and cut_margin > 1.7:
                        theta_deg = (math.degrees(math.atan2(y3, x3)) + 360.0) % 360.0
                        stitch_phase = int(theta_deg / 11.5) % 3
                        if stitch_phase in (0, 1):
                            color = crm[6] if y3 < 2.0 else yel[5]
                        else:
                            color = yel[4] if y3 < 0.0 else yel[3]

                draw.point((px, py), fill=color)

            else:  # kind == "side"
                is_bottom_edge = (py + 1 >= h) or (mat[py + 1][px] is None)
                is_top_edge = (py - 1 < 0) or (mat[py - 1][px] is None)

                if is_outer and not near_lining:
                    if is_top_edge and px < 18:
                        color = yel[1]
                    elif is_bottom_edge or px >= 16:
                        color = yel[0]
                    else:
                        color = yel[1] if py <= 6 else yel[0]
                elif is_outer and near_lining:
                    # Horn tip / lower horn edge next to lining: soft golden shade, no dark mark on cut
                    color = yel[2] if py >= 11 else yel[3]
                else:
                    t_h = (z - z_bot) / max(0.5, (z_top - z_bot))
                    x_norm = x3 / radius

                    # Front-top stitched piping seam where top plane meets front bolster
                    if t_h > 0.80 and cut_margin > 1.5 and y3 > 0.0:
                        theta_deg = (math.degrees(math.atan2(y3, x3)) + 360.0) % 360.0
                        stitch_phase = int(theta_deg / 11.5) % 3
                        color = crm[6] if stitch_phase == 0 else (yel[5] if stitch_phase == 1 else yel[3])
                    elif t_h > 0.58:
                        color = yel[5] if x_norm < -0.35 else (yel[4] if x_norm < 0.28 else yel[3])
                    elif t_h > 0.28:
                        color = yel[4] if x_norm < -0.52 else (yel[3] if x_norm < 0.22 else yel[2])
                    else:
                        color = yel[3] if x_norm < -0.62 else yel[2]

                    # Subtle plush fabric gather folds on front velvet bolster
                    if 0.22 <= t_h <= 0.65 and cut_margin > 2.2:
                        if px in (9, 15):
                            color = yel[4] if px == 9 else yel[2]
                        elif px == 10 and t_h < 0.50:
                            color = yel[2]

                draw.point((px, py), fill=color)

    # Add small soft opaque contact shadow directly underneath the cushion
    for px in range(w):
        lowest_y = -1
        for py in range(h):
            if mat[py][px] is not None:
                lowest_y = py
        if lowest_y != -1 and lowest_y + 1 < h and mat[lowest_y + 1][px] is None:
            shade = pav[0] if 6 <= px <= 24 else pav[1]
            draw.point((px, lowest_y + 1), fill=shade)

    # Slight bottom-right contact shadow tuck under right/concave base
    for py in range(8, h - 1):
        for px in range(18, w - 1):
            if mat[py][px] is not None and img.getpixel((px + 1, py + 1))[3] == 0:
                if mat[py + 1][px] is None:
                    draw.point((px + 1, py + 1), fill=pav[1])

    return img


def validate_sprite(img: Image.Image, expected_size=(32, 16)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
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
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_moonbite_cushion()
    validate_sprite(sprite, (32, 16))
    out_path = os.path.join(out_dir, "fa-moonbite-cushion.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()