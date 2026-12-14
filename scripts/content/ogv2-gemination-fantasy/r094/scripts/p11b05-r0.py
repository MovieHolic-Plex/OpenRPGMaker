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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_felt_tree_skirt() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    red = RAMP["red"]
    white = RAMP["white"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 3/4 foreshortened circular felt skirt geometry
    cx, cy = 15.3, 13.0
    rx, ry = 14.3, 10.8
    hrx, hry = 2.8, 2.2

    n_teeth = 16
    slit_min_deg = 56.0
    slit_max_deg = 86.0

    # 1. Build top-plane material grid ('red', 'white', or None)
    top: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)

            # Central trunk hole
            hnx = (x - cx) / hrx
            hny = (y - cy) / hry
            if hnx * hnx + hny * hny < 1.0:
                continue

            theta = math.atan2(ny, nx)
            if theta < 0.0:
                theta += 2.0 * math.pi
            theta_deg = math.degrees(theta)

            # Open radial wedge slit leading to central trunk hole
            if slit_min_deg <= theta_deg <= slit_max_deg:
                continue

            # Scalloped & zigzag white perimeter modulation
            u = (theta * n_teeth / (2.0 * math.pi)) % 1.0
            tri = 4.0 * abs(u - 0.5) - 1.0  # -1.0 at valleys, +1.0 at crests

            r_out = 0.97 + 0.045 * tri
            r_in = 0.74 + 0.060 * tri

            if r <= r_out:
                if r >= r_in:
                    top[y][x] = "white"
                else:
                    top[y][x] = "red"

    # Clean up any single-pixel thorny spurs on the discrete grid
    for _ in range(2):
        for y in range(h):
            for x in range(w):
                if top[y][x] is None:
                    continue
                orth = 0
                same_orth = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h and top[yy][xx] is not None:
                        orth += 1
                        if top[yy][xx] == top[y][x]:
                            same_orth += 1
                if orth < 2:
                    top[y][x] = None
                elif same_orth == 0:
                    top[y][x] = "red" if top[y][x] == "white" else "white"

    # 2. Extrude top surface downward in +y to create 3/4 thick felt front face
    part: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]
    mat: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if top[y][x] is not None:
                part[y][x] = "top_" + top[y][x]
                mat[y][x] = top[y][x]
                continue

            # Check vertical extrusion from top plane above
            nx = (x - cx) / rx
            ny_above = (y - 1 - cy) / ry
            near_center_hole = math.hypot(nx, ny_above) < 0.45

            if y - 1 >= 0 and top[y - 1][x] is not None:
                if top[y - 1][x] == "white":
                    part[y][x] = "side_white"
                    mat[y][x] = "white"
                else:
                    part[y][x] = "side_red_1"
                    mat[y][x] = "red"
            elif y - 2 >= 0 and top[y - 2][x] is not None:
                part[y][x] = "side_red_2"
                mat[y][x] = "red"
            elif not near_center_hole and y - 3 >= 0 and top[y - 3][x] is not None:
                part[y][x] = "side_red_3"
                mat[y][x] = "red"

    # 3. Shade top plane and front thickness faces (top-left light source)
    for y in range(h):
        for x in range(w):
            p = part[y][x]
            if p is None:
                continue

            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            theta = math.atan2(ny, nx)
            light = -0.62 * nx - 0.78 * ny

            if p == "top_red":
                # Gentle radial felt drape ripples + directional top-left lighting
                drape = 0.09 * math.sin(7.0 * theta + 0.6)
                val = light + drape

                # Raised plush collar highlight just outside the central hole
                hnx = (x - cx) / hrx
                hny = (y - cy) / hry
                hr = math.hypot(hnx, hny)

                # Recessed stitch seam right next to white zigzag border
                touches_white = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h and top[yy][xx] == "white":
                        touches_white = True
                        break

                if touches_white and light < 0.15:
                    col = red[1] if light < -0.35 else red[2]
                elif 1.15 <= hr <= 1.55 and (nx > -0.1 and ny > -0.1):
                    col = red[4]
                elif val > 0.30:
                    col = red[4]
                elif val > -0.18:
                    # Subtle felt nap texture in mid-lit zone
                    if val > 0.14 and ((x * 3 + y * 5) % 7 == 0):
                        col = red[4]
                    elif val < -0.06 and ((x * 5 + y * 3) % 7 == 0):
                        col = red[2]
                    else:
                        col = red[3]
                elif val > -0.52:
                    col = red[2]
                else:
                    col = red[1]
                px[x, y] = col

            elif p == "top_white":
                if light > 0.48:
                    col = white[6]
                elif light > 0.08:
                    col = white[5]
                elif light > -0.30:
                    col = white[4]
                else:
                    col = white[3]
                px[x, y] = col

            elif p == "side_white":
                px[x, y] = white[2] if nx < 0.15 else white[1]

            elif p == "side_red_1":
                px[x, y] = red[2] if nx < -0.2 else red[1]

            elif p in ("side_red_2", "side_red_3"):
                px[x, y] = red[1]

    # 4. Outline each material with the darkest shade of its own ramp
    is_outline = [[False for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if part[y][x] is None:
                continue
            boundary = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < h) or part[yy][xx] is None:
                    boundary = True
                    break
            if boundary:
                is_outline[y][x] = True
                if mat[y][x] == "white":
                    px[x, y] = white[0]
                else:
                    px[x, y] = red[0]

    # 5. Stamp 5 foreshortened 6-pointed white snowflakes on the red felt surface
    # 5x3 pattern represents 6 hexagonal arms at 0, 60, 120, 180, 240, 300 deg in 3/4 view
    snowflake_centers = [
        (11, 17),  # front-left
        (8, 12),   # mid-left
        (14, 7),   # top
        (21, 10),  # top-right
        (22, 15),  # right (above wedge slit)
    ]
    snowflake_offsets = [
        (0, 0, "center"),
        (-1, 0, "inner"),
        (1, 0, "inner"),
        (-2, 0, "tip"),
        (2, 0, "tip"),
        (-1, -1, "upper"),
        (1, -1, "upper"),
        (-1, 1, "lower"),
        (1, 1, "lower"),
    ]

    snowflake_mask = [[False for _ in range(w)] for _ in range(h)]
    for sx, sy in snowflake_centers:
        nx = (sx - cx) / rx
        ny = (sy - cy) / ry
        lit = (-0.62 * nx - 0.78 * ny) > -0.10
        for ox, oy, role in snowflake_offsets:
            xx, yy = sx + ox, sy + oy
            if 0 <= xx < w and 0 <= yy < h:
                if part[yy][xx] == "top_red" and not is_outline[yy][xx]:
                    snowflake_mask[yy][xx] = True
                    if role == "center":
                        px[xx, yy] = white[6] if lit else white[5]
                    elif role in ("inner", "upper"):
                        px[xx, yy] = white[5] if lit else white[4]
                    else:
                        px[xx, yy] = white[4] if lit else white[3]

    # Add subtle 1px felt drop-relief under snowflake lower arms for crisp readability
    for y in range(h - 1):
        for x in range(w):
            if snowflake_mask[y][x] and not snowflake_mask[y + 1][x]:
                if part[y + 1][x] == "top_red" and not is_outline[y + 1][x]:
                    nx = (x - cx) / rx
                    ny = (y + 1 - cy) / ry
                    light = -0.62 * nx - 0.78 * ny
                    px[x, y + 1] = red[2] if light > -0.25 else red[1]

    # 6. Soft opaque floor contact shadow beneath ground-contact base edges
    for y in range(h - 1):
        for x in range(w):
            p = part[y][x]
            if p in ("side_red_2", "side_red_3"):
                if part[y + 1][x] is None and px[x, y + 1][3] == 0:
                    nx = (x - cx) / rx
                    px[x, y + 1] = ink[0] if nx > -0.15 else pavement[0]
                if x + 1 < w and part[y + 1][x + 1] is None and px[x + 1, y + 1][3] == 0:
                    if y >= 18:
                        px[x + 1, y + 1] = pavement[0]

    # Small contact shadow along the left vertical cut edge of the wedge slit
    for y in range(15, h - 1):
        for x in range(13, 18):
            if part[y][x] is not None and x + 1 < w and part[y][x + 1] is None:
                if px[x + 1, y][3] == 0 and y >= 17:
                    px[x + 1, y] = pavement[0]

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_felt_tree_skirt()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-felt-tree-skirt.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()