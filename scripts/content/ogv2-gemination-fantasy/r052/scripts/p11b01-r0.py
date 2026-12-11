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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            valid.add((r, g, b))
    return valid


def validate_sprite(img: Image.Image, valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette")


def draw_scroll_end_table() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    blue = [hex_to_rgba(c) for c in PALETTE["blue"]]
    cream = [hex_to_rgba(c) for c in PALETTE["cream"]]
    darkwood = [hex_to_rgba(c) for c in PALETTE["darkwood"]]
    shadow_dark = hex_to_rgba(PALETTE["ink"][0])
    shadow_soft = hex_to_rgba(PALETTE["pavement"][0])

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    # 1. Opaque floor contact shadow (offset down-right from top-left light)
    shadow_rows = {
        26: [(24, 25, shadow_soft)],
        27: [(6, 6, shadow_soft), (25, 25, shadow_dark), (26, 26, shadow_soft)],
        28: [(6, 6, shadow_soft), (7, 7, shadow_dark), (24, 25, shadow_dark), (26, 26, shadow_soft)],
        29: [(7, 7, shadow_soft), (8, 9, shadow_dark), (22, 24, shadow_dark), (25, 25, shadow_soft)],
        30: [(9, 10, shadow_soft), (11, 21, shadow_dark), (22, 23, shadow_soft)],
    }
    for y, spans in shadow_rows.items():
        for x0, x1, col in spans:
            for x in range(x0, x1 + 1):
                put(x, y, col)

    # 2. Single sculpted dark wooden foot (elliptical 3/4 plinth)
    foot_rows = {
        22: [(10, 21, darkwood[0])],
        23: [(8, 9, darkwood[0]), (10, 21, darkwood[2]), (22, 23, darkwood[0])],
        24: [
            (7, 7, darkwood[0]),
            (8, 11, darkwood[4]),
            (12, 18, darkwood[3]),
            (19, 22, darkwood[2]),
            (23, 23, darkwood[1]),
            (24, 24, darkwood[0]),
        ],
        25: [
            (7, 7, darkwood[0]),
            (8, 10, darkwood[4]),
            (11, 16, darkwood[3]),
            (17, 20, darkwood[2]),
            (21, 23, darkwood[1]),
            (24, 24, darkwood[0]),
        ],
        26: [
            (7, 7, darkwood[0]),
            (8, 8, darkwood[4]),
            (9, 12, darkwood[5]),
            (13, 15, darkwood[4]),
            (16, 19, darkwood[3]),
            (20, 21, darkwood[2]),
            (22, 23, darkwood[1]),
            (24, 24, darkwood[0]),
        ],
        27: [
            (7, 7, darkwood[0]),
            (8, 8, darkwood[3]),
            (9, 12, darkwood[4]),
            (13, 16, darkwood[3]),
            (17, 20, darkwood[2]),
            (21, 23, darkwood[1]),
            (24, 24, darkwood[0]),
        ],
        28: [
            (8, 9, darkwood[0]),
            (10, 13, darkwood[3]),
            (14, 17, darkwood[2]),
            (18, 21, darkwood[1]),
            (22, 23, darkwood[0]),
        ],
        29: [(10, 21, darkwood[0])],
    }
    for y, spans in foot_rows.items():
        for x0, x1, col in spans:
            for x in range(x0, x1 + 1):
                put(x, y, col)

    # 3. Single central pedestal carved like a rolled scroll:
    # Spiral end shown on the front-left profile with 3/4 cylindrical barrel receding back-right
    # and flat bottom scroll tail resting across the wooden foot.
    scroll_map = {
        14: {
            10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0, 18: 0,
            19: 1, 20: 1, 21: 1, 22: 0,
        },
        15: {
            9: 0, 10: 2, 11: 2, 12: 3, 13: 3, 14: 2, 15: 2, 16: 1, 17: 1,
            18: 2, 19: 2, 20: 2, 21: 1, 22: 1, 23: 0,
        },
        16: {
            9: 0, 10: 5, 11: 6, 12: 6, 13: 5, 14: 5, 15: 4, 16: 3, 17: 2,
            18: 3, 19: 4, 20: 3, 21: 2, 22: 1, 23: 0,
        },
        17: {
            9: 0, 10: 5, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 3,
            18: 4, 19: 4, 20: 3, 21: 2, 22: 1, 23: 0,
        },
        18: {
            9: 0, 10: 6, 11: 1, 12: 5, 13: 6, 14: 5, 15: 4, 16: 1, 17: 4,
            18: 4, 19: 3, 20: 3, 21: 2, 22: 1, 23: 0,
        },
        19: {
            9: 0, 10: 5, 11: 1, 12: 5, 13: 1, 14: 1, 15: 4, 16: 1, 17: 4,
            18: 3, 19: 3, 20: 3, 21: 2, 22: 1, 23: 0,
        },
        20: {
            9: 0, 10: 5, 11: 1, 12: 5, 13: 1, 14: 6, 15: 4, 16: 1, 17: 3,
            18: 3, 19: 3, 20: 2, 21: 2, 22: 1, 23: 0,
        },
        21: {
            9: 0, 10: 4, 11: 1, 12: 4, 13: 1, 14: 1, 15: 1, 16: 1, 17: 3,
            18: 2, 19: 2, 20: 2, 21: 1, 22: 1, 23: 0,
        },
        22: {
            8: 0, 9: 5, 10: 4, 11: 1, 12: 4, 13: 4, 14: 4, 15: 3, 16: 3,
            17: 2, 18: 2, 19: 1, 20: 1, 21: 1, 22: 0,
        },
        23: {
            8: 0, 9: 6, 10: 4, 11: 2, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1,
            17: 1, 18: 1, 19: 2, 20: 2, 21: 0,
        },
        24: {
            8: 0, 9: 4, 10: 4, 11: 4, 12: 3, 13: 3, 14: 3, 15: 3, 16: 2,
            17: 2, 18: 2, 19: 1, 20: 0,
        },
        25: {
            9: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0,
            18: 0, 19: 0,
        },
    }
    for y, row_dict in scroll_map.items():
        for x, idx in row_dict.items():
            put(x, y, cream[idx])

    # 4. Round blue tabletop in 3/4 top-down perspective (24x12 top ellipse + 2px rim depth)
    top_spans = {
        1: (11, 20),
        2: (8, 23),
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (8, 23),
        12: (11, 20),
    }
    full_spans = {
        1: (11, 20),
        2: (8, 23),
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }

    def in_spans(spans: dict[int, tuple[int, int]], x: int, y: int) -> bool:
        if y not in spans:
            return False
        x0, x1 = spans[y]
        return x0 <= x <= x1

    for y, (x0, x1) in full_spans.items():
        for x in range(x0, x1 + 1):
            # 1px outer silhouette outline in darkest blue
            is_outline = not (
                in_spans(full_spans, x - 1, y)
                and in_spans(full_spans, x + 1, y)
                and in_spans(full_spans, x, y - 1)
                and in_spans(full_spans, x, y + 1)
            )
            if is_outline:
                put(x, y, blue[0])
                continue

            if in_spans(top_spans, x, y):
                # Check if pixel sits on the front bevel lip between top plane and vertical rim
                is_front_bevel = y >= 8 and not in_spans(top_spans, x, y + 1)
                if is_front_bevel:
                    if 6 <= x <= 9:
                        put(x, y, blue[5])
                    elif x <= 13:
                        put(x, y, blue[4])
                    elif x <= 18:
                        put(x, y, blue[3])
                    else:
                        put(x, y, blue[2])
                    continue

                # Top-left rim catchlight right inside the back-left outline
                near_back_left_edge = (
                    not in_spans(full_spans, x, y - 2) or not in_spans(full_spans, x - 2, y)
                )
                if near_back_left_edge and y <= 6 and x <= 16:
                    if (y == 2 and 11 <= x <= 14) or (y == 3 and 8 <= x <= 10) or (y == 4 and 6 <= x <= 7):
                        put(x, y, blue[5])
                    else:
                        put(x, y, blue[4])
                    continue

                # Subtle engraved oval ring inlay on the tabletop surface
                r_ring = ((x - 15.5) / 7.8) ** 2 + ((y - 6.5) / 3.4) ** 2
                if 0.78 <= r_ring <= 1.18:
                    diag = (x - 15.5) + (y - 6.5) * 1.5
                    if diag < 0:
                        put(x, y, blue[2])
                    elif 16 <= x <= 19 and y in (8, 9):
                        put(x, y, blue[5])
                    else:
                        put(x, y, blue[4])
                    continue

                # Smooth top-left to bottom-right illumination across the flat blue plane
                d = (x - 15.5) * 0.8 + (y - 6.5) * 1.4
                if d < -3.0:
                    put(x, y, blue[4])
                elif d <= 4.5:
                    put(x, y, blue[3])
                else:
                    put(x, y, blue[2])
            else:
                # Vertical 2px curved front/side apron skirt of tabletop
                if 6 <= x <= 7:
                    put(x, y, blue[4])
                elif x <= 9:
                    put(x, y, blue[3])
                elif x <= 15:
                    put(x, y, blue[2])
                else:
                    put(x, y, blue[1])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgb_set()
    sprite = draw_scroll_end_table()
    if sprite.size != (32, 32):
        raise ValueError(f"Expected 32x32 sprite, got {sprite.size}")
    validate_sprite(sprite, valid_rgbs)

    out_path = os.path.join(out_dir, "fa-library-scroll-end-table.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()