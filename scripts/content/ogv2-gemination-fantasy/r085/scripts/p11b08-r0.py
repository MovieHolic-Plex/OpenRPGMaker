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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMPS.values() for rgba in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def lid_seam_y(x: int) -> int:
    if x in (4, 27):
        return 13
    if x in (5, 6, 7, 24, 25, 26):
        return 14
    return 15


def draw_round_loaf_accordion_case() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow beneath the rounded loaf base (offset slightly bottom-right)
    shadow_outer = col("pavement", 0)
    shadow_core = col("ink", 0)
    draw.line([(6, 24), (27, 24)], fill=shadow_outer)
    draw.line([(5, 25), (27, 25)], fill=shadow_outer)
    draw.line([(7, 25), (25, 25)], fill=shadow_core)
    draw.line([(6, 26), (26, 26)], fill=shadow_outer)
    draw.line([(8, 26), (24, 26)], fill=shadow_core)
    draw.line([(9, 27), (23, 27)], fill=shadow_outer)
    draw.line([(11, 27), (21, 27)], fill=shadow_core)
    draw.line([(12, 28), (20, 28)], fill=shadow_outer)

    # 2. Plump round-loaf silhouette with slight upper-lid crust overhang (y=12..15)
    body_spans: dict[int, tuple[int, int]] = {
        6: (12, 19),
        7: (9, 22),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
        25: (8, 23),
        26: (11, 20),
    }

    def in_body(x: int, y: int) -> bool:
        if y not in body_spans:
            return False
        x0, x1 = body_spans[y]
        return x0 <= x <= x1

    # Top-left directional light vector
    lx, ly, lz = -0.54, -0.46, 0.70

    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            # Material-specific darkest outline (cha[0])
            if not (
                in_body(x - 1, y)
                and in_body(x + 1, y)
                and in_body(x, y - 1)
                and in_body(x, y + 1)
            ):
                px[x, y] = col("cha", 0)
                continue

            sy = lid_seam_y(x)
            if y < sy:
                # 3/4 Top plane: high domed loaf lid facing primarily upward
                nx = (x - 15.5) / 13.0
                ny = (y - 11.2) / 6.8
                nz_sq = max(0.18, 1.0 - 0.65 * nx * nx - 0.55 * ny * ny)
                nz = math.sqrt(nz_sq)
                n_len = math.sqrt(nx * nx + ny * ny + nz * nz)
                dot = (nx * lx + ny * ly + nz * lz) / n_len

                if dot > 0.77:
                    shade = 6
                elif dot > 0.60:
                    shade = 5
                elif dot > 0.38:
                    shade = 4
                elif dot > 0.16:
                    shade = 3
                else:
                    shade = 2
            else:
                # Front face: rounded leather belly curving downward into loaf base
                nx = (x - 15.5) / 12.2
                ny = 0.42 + max(0.0, (y - 16.0) / 10.5) * 0.52
                nz_sq = max(0.08, 1.0 - 0.72 * nx * nx - 0.55 * ny * ny)
                nz = math.sqrt(nz_sq)
                n_len = math.sqrt(nx * nx + ny * ny + nz * nz)
                dot = (nx * lx + ny * ly + nz * lz) / n_len

                if dot > 0.54:
                    shade = 5
                elif dot > 0.32:
                    shade = 4
                elif dot > 0.08:
                    shade = 3
                elif dot > -0.14:
                    shade = 2
                else:
                    shade = 1

                # Subtle reflected ground bounce light along right-lower belly curve
                if x in (23, 24) and y in (20, 21, 22) and shade == 1:
                    shade = 2

            px[x, y] = col("cha", shade)

    # Top-left dome specular leather sheen and subtle pebble-grain accents
    for sx, sy in [(8, 9), (9, 9), (9, 8), (10, 8), (8, 10)]:
        px[sx, sy] = col("cha", 7)
    for gx, gy, g_idx in [
        (12, 11, 6),
        (15, 11, 5),
        (19, 12, 3),
        (10, 18, 5),
        (12, 20, 3),
        (19, 19, 2),
        (21, 17, 3),
    ]:
        px[gx, gy] = col("cha", g_idx)

    # 3. Tailored contoured leather panel seams curving over the loaf dome and front
    left_dome_seam = [(10, 7), (9, 8), (8, 9), (8, 10), (7, 11), (7, 12), (7, 13)]
    for sx, sy in left_dome_seam:
        px[sx, sy] = col("cha", 3)
        px[sx + 1, sy] = col("cha", 6 if sy <= 11 else 5)

    left_front_seam = [(8, 16), (8, 17), (8, 18), (8, 19), (8, 20), (8, 21), (9, 22), (9, 23)]
    for sx, sy in left_front_seam:
        px[sx, sy] = col("cha", 2 if sy <= 20 else 1)
        px[sx + 1, sy] = col("cha", 5 if sy <= 18 else (4 if sy <= 21 else 3))

    right_dome_seam = [(21, 7), (22, 8), (23, 9), (23, 10), (24, 11), (24, 12), (24, 13)]
    for sx, sy in right_dome_seam:
        px[sx, sy] = col("cha", 2)
        px[sx - 1, sy] = col("cha", 5 if sy <= 10 else 4)

    right_front_seam = [(23, 16), (23, 17), (23, 18), (23, 19), (23, 20), (23, 21), (22, 22), (22, 23)]
    for sx, sy in right_front_seam:
        px[sx, sy] = col("cha", 1)
        px[sx - 1, sy] = col("cha", 3 if sy <= 20 else 2)

    # 4. Closed leather piping welt & fine saddle-stitching (snugly shut, zero opening)
    for x in range(4, 28):
        sy = lid_seam_y(x)
        # Molded leather piping welt
        if x <= 10:
            px[x, sy] = col("wood", 3)
        elif x <= 19:
            px[x, sy] = col("wood", 2)
        else:
            px[x, sy] = col("wood", 1)

        # Lid lip overhang shadow on lower body
        if 5 <= x <= 26:
            px[x, sy + 1] = col("cha", 2 if x <= 9 else 1)

        # Upper lid lip bevel and fine alternating saddle-stitches
        if 5 <= x <= 26:
            if x % 2 == 0 and x not in (14, 16, 18, 26):
                px[x, sy - 1] = col("cha", 7 if x <= 12 else 5)
            else:
                if x <= 10:
                    px[x, sy - 1] = col("cha", 6)
                elif x <= 18:
                    px[x, sy - 1] = col("cha", 5)
                elif x <= 23:
                    px[x, sy - 1] = col("cha", 4)
                else:
                    px[x, sy - 1] = col("cha", 3)

    # 5. Central brass latch locking the closed lid to the front body (x=13..18, y=14..20)
    for sx, sy in [(19, 16), (19, 17), (19, 18), (19, 19), (18, 20), (15, 21), (16, 21), (17, 21), (18, 21)]:
        px[sx, sy] = col("cha", 1)

    # Brass outline using darkest shade of yellow ramp (yellow[0])
    for x in range(14, 18):
        px[x, 14] = col("yellow", 0)
        px[x, 20] = col("yellow", 0)
    for y in range(15, 20):
        px[13, y] = col("yellow", 0)
        px[18, y] = col("yellow", 0)

    # Brass hasp & lock plate shading
    brass_rows = {
        15: [5, 4, 3, 2],  # Upper lid clasp plate
        16: [3, 1, 1, 2],  # Horizontal hinge crease over closed seam
        17: [5, 4, 3, 2],  # Lower lock plate bevel
        18: [4, 0, 4, 1],  # Keyhole / catch pin center
        19: [3, 2, 2, 1],  # Lower lock plate base
    }
    for y, shades in brass_rows.items():
        for i, s_idx in enumerate(shades):
            px[14 + i, y] = col("yellow", s_idx)

    # 6. Sturdy arched dark-brown leather carrying handle on top plane (x=9..22, y=4..10)
    # Handle cast shadow onto the top loaf dome underneath the arch
    for x in range(12, 20):
        px[x, 9] = col("cha", 3 if x <= 15 else 2)
    px[21, 10] = col("cha", 2)
    px[22, 10] = col("cha", 2)

    # Left and right saddle-leather anchor tabs on dome
    left_tab = {
        (10, 8): 0, (11, 8): 4, (12, 8): 0,
        (9, 9): 0,  (10, 9): 5, (11, 9): 3, (12, 9): 0,
        (10, 10): 0, (11, 10): 0,
    }
    right_tab = {
        (19, 8): 0, (20, 8): 3, (21, 8): 0,
        (19, 9): 0, (20, 9): 3, (21, 9): 2, (22, 9): 0,
        (20, 10): 0, (21, 10): 0,
    }
    for (hx, hy), s_idx in {**left_tab, **right_tab}.items():
        px[hx, hy] = col("wood", s_idx)

    # Arched top grip bar & side posts (leaving y=8, x=13..18 open showing lit dome beneath)
    for x in range(12, 20):
        px[x, 4] = col("wood", 0)

    handle_pixels = {
        # y = 5
        (11, 5): 0, (12, 5): 6, (13, 5): 6, (14, 5): 6, (15, 5): 5,
        (16, 5): 5, (17, 5): 5, (18, 5): 4, (19, 5): 4, (20, 5): 0,
        # y = 6
        (10, 6): 0, (11, 6): 5, (12, 6): 4, (13, 6): 4, (14, 6): 4,
        (15, 6): 3, (16, 6): 3, (17, 6): 3, (18, 6): 2, (19, 6): 2,
        (20, 6): 2, (21, 6): 0,
        # y = 7 (underside arch outline at x=13..18)
        (10, 7): 0, (11, 7): 4, (12, 7): 2,
        (13, 7): 0, (14, 7): 0, (15, 7): 0, (16, 7): 0, (17, 7): 0, (18, 7): 0,
        (19, 7): 2, (20, 7): 2, (21, 7): 0,
    }
    for (hx, hy), s_idx in handle_pixels.items():
        px[hx, hy] = col("wood", s_idx)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_round_loaf_accordion_case()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-round-loaf-accordion-case.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()