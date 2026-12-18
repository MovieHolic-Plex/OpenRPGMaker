import math
import os
import pathlib
import random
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def cubic_bezier(p0, p1, p2, p3, t: float) -> tuple[float, float]:
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return (x, y)


def draw_round_base(img: Image.Image) -> None:
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    ink = RAMP["ink"]

    cx, cy = 15.5, 25.0
    rx, ry = 11.6, 3.3

    # 1. Soft opaque contact shadow shifted slightly down-right (top-left lighting)
    for y in range(25, 32):
        for x in range(5, 30):
            dx = (x - (cx + 0.9)) / (rx + 0.5)
            dy = (y - (cy + 2.9)) / (ry + 0.35)
            d = dx * dx + dy * dy
            if d <= 1.0:
                set_px(img, x, y, darkwood[0] if d < 0.78 else ink[0])

    # Precompute top ellipse column vertical bounds
    top_bounds: dict[int, tuple[int, int]] = {}
    for x in range(32):
        ys = [
            y
            for y in range(20, 30)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
        ]
        if ys:
            top_bounds[x] = (min(ys), max(ys))

    # 2. Cylindrical front face (3px vertical thickness below top plane)
    front_depth = 2
    for x, (y_top, y_front_rim) in top_bounds.items():
        y_bot = y_front_rim + front_depth
        if x == min(top_bounds) or x == max(top_bounds):
            for y in range(y_top, y_bot + 1):
                set_px(img, x, y, wood[1] if x < cx else wood[0])
            continue

        for y in range(y_front_rim + 1, y_bot + 1):
            if y == y_bot:
                set_px(img, x, y, wood[0])
            else:
                # Cylindrical horizontal shading from top-left light + subtle vertical wood grain
                if x <= 9:
                    col = wood[4]
                elif x <= 14:
                    col = wood[3] if x != 12 else wood[4]
                elif x <= 19:
                    col = wood[2] if x != 16 else wood[3]
                elif x <= 23:
                    col = wood[1] if x == 22 else wood[2]
                else:
                    col = wood[1]
                set_px(img, x, y, col)

    # 3. Top plane of the round chestnut base (clearly visible 3/4 top-down disc)
    for x, (y_top, y_front_rim) in top_bounds.items():
        if x == min(top_bounds) or x == max(top_bounds):
            continue
        for y in range(y_top, y_front_rim + 1):
            if y == y_top:
                # Back outline of the wooden base
                set_px(img, x, y, wood[1] if x <= 15 else wood[0])
                continue

            if y == y_front_rim:
                # Front bevel rim separating top plane from front cylinder wall
                if 8 <= x <= 12:
                    col = cedar[5]
                elif 6 <= x <= 15:
                    col = wood[6]
                elif 16 <= x <= 20:
                    col = wood[5]
                else:
                    col = wood[4]
                set_px(img, x, y, col)
                continue

            # Interior top plane with concentric wood grain ring & directional light
            ndx = (x - cx) / rx
            ndy = (y - cy) / ry
            ring_r = math.sqrt(ndx * ndx + ndy * ndy)

            if x <= 12:
                col = wood[5]
            elif x <= 20:
                col = wood[4]
            else:
                col = wood[3]

            # Subtle concentric wood-grain ring
            if 0.48 <= ring_r <= 0.64:
                if ndx + ndy < -0.15:
                    col = wood[6]
                elif ndx + ndy > 0.2:
                    col = wood[3] if x <= 20 else wood[2]

            set_px(img, x, y, col)

    # 4. Cast shadows on the base top plane (grounding branch root & floating spectacles)
    # Shadow under hanging spectacles (centered around x=16..22, y=25..26)
    spec_shadow_core = [(17, 25), (18, 25), (19, 25), (18, 26)]
    spec_shadow_soft = [(15, 25), (16, 25), (20, 25), (21, 25), (16, 26), (17, 26), (19, 26), (20, 26)]
    for sx, sy in spec_shadow_soft:
        set_px(img, sx, sy, wood[3])
    for sx, sy in spec_shadow_core:
        set_px(img, sx, sy, wood[2])

    # Small root shadow extending down-right from branch base
    for sx, sy in [(10, 25), (11, 25), (10, 26), (11, 26)]:
        set_px(img, sx, sy, wood[2])
    set_px(img, 12, 26, wood[3])


def draw_curved_branch(img: Image.Image) -> None:
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]

    # Dense centerline sampling along two smooth cubic Beziers:
    # Seg 1: rises from left side of base top plane up-left
    # Seg 2: arches over top to right tip
    samples: list[tuple[float, float, float]] = []

    p0, p1, p2, p3 = (8.6, 25.2), (4.5, 21.0), (3.4, 12.0), (7.2, 6.2)
    for i in range(120):
        t = i / 119.0
        bx, by = cubic_bezier(p0, p1, p2, p3, t)
        rad = 2.05 * (1.0 - t) + 1.72 * t
        samples.append((bx, by, rad))

    q0, q1, q2, q3 = (7.2, 6.2), (10.5, 1.1), (19.6, 1.3), (25.5, 3.1)
    for i in range(140):
        t = i / 139.0
        bx, by = cubic_bezier(q0, q1, q2, q3, t)
        rad = 1.72 * (1.0 - t) + 1.38 * t
        samples.append((bx, by, rad))

    branch_mask: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    for x in range(1, 29):
        for y in range(1, 27):
            best_norm = 999.0
            best_info = (0.0, 0.0, 1.0, 999.0)
            for bx, by, rad in samples:
                dx = x - bx
                dy = y - by
                dist = math.hypot(dx, dy)
                norm = dist / rad
                if norm < best_norm:
                    best_norm = norm
                    best_info = (dx, dy, rad, norm)
            if best_norm <= 1.0:
                branch_mask[(x, y)] = best_info

    # Shade branch interior first, then apply material-ramp outline
    for (x, y), (dx, dy, rad, _norm) in branch_mask.items():
        # Directional top-left lighting across cylindrical wood cross-section
        light_dot = (-0.62 * dx - 0.78 * dy) / max(rad, 0.1)
        if light_dot > 0.42:
            col = cedar[5] if y <= 4 and 11 <= x <= 19 else wood[6]
        elif light_dot > 0.10:
            col = wood[5]
        elif light_dot > -0.25:
            col = wood[4]
        elif light_dot > -0.58:
            col = wood[3]
        else:
            col = wood[2]

        # Subtle organic bark grain streaks
        if (x + y * 2) % 7 == 0 and col in (wood[4], wood[5]):
            col = wood[3] if col == wood[4] else wood[4]

        set_px(img, x, y, col)

    # Outline branch perimeter with wood[0] / wood[1], blending seamlessly into base at root
    nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for x, y in branch_mask:
        is_edge = any((x + ox, y + oy) not in branch_mask for ox, oy in nbrs)
        if not is_edge:
            continue
        # Root mortise blend inside the wooden base top plane
        if y >= 25 and 7 <= x <= 10:
            if x <= 8:
                set_px(img, x, y, wood[5] if y == 25 else wood[4])
            else:
                set_px(img, x, y, wood[1] if y == 25 else wood[2])
            continue

        dx, dy, _rad, _norm = branch_mask[(x, y)]
        if dx < -0.3 and dy < -0.3 and y < 22:
            set_px(img, x, y, wood[1])
        else:
            set_px(img, x, y, wood[0])

    # Small pruned bark knot/twig stub on outer-left trunk so it reads unmistakably as a branch
    set_px(img, 2, 11, wood[1])
    set_px(img, 1, 12, wood[0])
    set_px(img, 2, 12, wood[5])
    set_px(img, 3, 12, wood[5])
    set_px(img, 2, 13, wood[0])

    # Crisp 3D upturned branch tip & lighter cut wood end-grain at x=25..28, y=2..4
    # (Extending past the hanging spectacle hook at x=24..25)
    for tx in range(25, 29):
        for ty in range(1, 6):
            if tx >= 26 and ty == 5:
                img.putpixel((tx, ty), (0, 0, 0, 0))
    set_px(img, 25, 2, wood[0])
    set_px(img, 25, 3, wood[5])
    set_px(img, 25, 4, wood[0])

    set_px(img, 26, 2, wood[0])
    set_px(img, 26, 3, wood[6])
    set_px(img, 26, 4, wood[0])

    set_px(img, 27, 2, wood[0])
    set_px(img, 27, 3, cedar[5])  # 3D cut end-grain face
    set_px(img, 27, 4, wood[0])

    set_px(img, 28, 3, wood[0])


def draw_round_lens(img: Image.Image, cx: int, cy: int) -> None:
    steel = RAMP["steel"]
    orange = RAMP["orange"]
    white = RAMP["white"]

    # 21-pixel interior warm amber glass with diagonal sheen & crisp specular highlight
    amber_map = {
        (-1, -2): orange[2],
        (0, -2): orange[4],
        (1, -2): orange[3],
        (-2, -1): orange[4],
        (-1, -1): white[6],   # crisp top-left glass glint
        (0, -1): orange[5],
        (1, -1): orange[4],
        (2, -1): orange[2],
        (-2, 0): orange[5],
        (-1, 0): orange[4],
        (0, 0): orange[3],
        (1, 0): orange[3],
        (2, 0): orange[2],
        (-2, 1): orange[3],
        (-1, 1): orange[3],
        (0, 1): orange[2],
        (1, 1): orange[2],
        (2, 1): orange[1],
        (-1, 2): orange[2],
        (0, 2): orange[2],
        (1, 2): orange[3],    # subtle lower-right bounce light
    }
    for (dx, dy), col in amber_map.items():
        set_px(img, cx + dx, cy + dy, col)

    # 16-pixel circular metallic wire rim shaded from top-left light with dark steel sel-out
    rim_map = {
        (-1, -3): steel[2],
        (0, -3): steel[3],
        (1, -3): steel[1],
        (-2, -2): steel[4],
        (2, -2): steel[1],
        (-3, -1): steel[2],
        (-3, 0): steel[2],
        (-3, 1): steel[1],
        (3, -1): steel[1],
        (3, 0): steel[0],
        (3, 1): steel[0],
        (-2, 2): steel[1],
        (2, 2): steel[0],
        (-1, 3): steel[0],
        (0, 3): steel[0],
        (1, 3): steel[0],
    }
    for (dx, dy), col in rim_map.items():
        set_px(img, cx + dx, cy + dy, col)


def draw_hanging_spectacles(img: Image.Image) -> None:
    steel = RAMP["steel"]

    # 1. Ear-hook tip tucking behind the branch near its tip (drawn before front shaft)
    set_px(img, 27, 1, steel[1])
    set_px(img, 27, 2, steel[2])

    # 2. Two 7x7 round amber lenses hanging diagonally under gravity
    # Upper-right lens at (24, 11), lower-left lens at (17, 17)
    draw_round_lens(img, 24, 11)
    draw_round_lens(img, 17, 17)

    # 3. Curved metallic nose bridge connecting the two round lenses
    set_px(img, 19, 13, steel[1])
    set_px(img, 20, 13, steel[5])
    set_px(img, 21, 13, steel[4])
    set_px(img, 19, 14, steel[4])
    set_px(img, 20, 14, steel[0])
    set_px(img, 21, 14, steel[0])

    # 4. Upper temple arm: hooks securely over the branch tip (x=24..26, y=1..3)
    # and descends cleanly to the outer hinge of the upper lens at (27, 10)
    upper_arm = [
        (24, 1, steel[1]),
        (25, 1, steel[6]),
        (26, 1, steel[5]),
        (24, 2, steel[0]),
        (25, 2, steel[5]),
        (24, 3, steel[0]),
        (25, 3, steel[4]),
        (25, 4, steel[0]),
        (26, 4, steel[5]),
        (25, 5, steel[0]),
        (26, 5, steel[4]),
        (26, 6, steel[0]),
        (27, 6, steel[5]),
        (26, 7, steel[0]),
        (27, 7, steel[4]),
        (27, 8, steel[0]),
        (28, 8, steel[5]),
        (27, 9, steel[0]),
        (28, 9, steel[4]),
        (27, 10, steel[4]),
        (28, 10, steel[5]),
        (28, 11, steel[0]),
    ]
    for ax, ay, col in upper_arm:
        set_px(img, ax, ay, col)

    # 5. Lower temple arm: extends parallel into 3/4 depth from outer hinge (14, 17),
    # ending in a matching curved earpiece dangling freely in space
    lower_arm = [
        (13, 17, steel[4]),
        (13, 18, steel[0]),
        (12, 16, steel[0]),
        (13, 16, steel[5]),
        (12, 15, steel[0]),
        (13, 15, steel[4]),
        (11, 14, steel[0]),
        (12, 14, steel[5]),
        (11, 13, steel[1]),
        (12, 13, steel[4]),
        (11, 12, steel[5]),
        (12, 12, steel[1]),
        (10, 13, steel[0]),
    ]
    for ax, ay, col in lower_arm:
        set_px(img, ax, ay, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def build_spectacle_stand() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_round_base(img)
    draw_curved_branch(img)
    draw_hanging_spectacles(img)
    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-maple-seed-spectacle-stand"
    sprite = build_spectacle_stand()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()