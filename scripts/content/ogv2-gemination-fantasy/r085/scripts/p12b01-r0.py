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


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hspan(img: Image.Image, x1: int, x2: int, y: int, hex_color: str) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, hex_color)


def draw_moss_mound(img: Image.Image) -> None:
    ink = PALETTE["ink"]
    fol = PALETTE["foliage"]
    mos = PALETTE["moss"]

    # Opaque ground contact shadow beneath the low moss mound
    put(img, 27, 26, ink[0])
    put(img, 28, 26, ink[1])
    hspan(img, 7, 8, 27, ink[1])
    hspan(img, 23, 26, 27, ink[0])
    put(img, 27, 27, ink[1])
    hspan(img, 7, 8, 28, ink[1])
    hspan(img, 9, 23, 28, ink[0])
    hspan(img, 24, 25, 28, ink[1])
    hspan(img, 12, 20, 29, ink[1])

    # Low cushioned moss mound silhouette
    moss_spans: dict[int, list[tuple[int, int]]] = {
        7: [(8, 12), (20, 23)],
        8: [(6, 25)],
        9: [(5, 26)],
        10: [(4, 27)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(2, 29)],
        16: [(2, 29)],
        17: [(2, 29)],
        18: [(2, 29)],
        19: [(2, 29)],
        20: [(2, 29)],
        21: [(3, 29)],
        22: [(3, 28)],
        23: [(3, 28)],
        24: [(4, 27)],
        25: [(5, 26)],
        26: [(7, 25)],
        27: [(9, 22)],
    }

    moss_mask: set[tuple[int, int]] = set()
    for y, spans in moss_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                moss_mask.add((x, y))

    def ridge_y(x: int) -> int:
        if x <= 6:
            return 20
        if x <= 10:
            return 21
        if x <= 13:
            return 22
        if x <= 17:
            return 21
        if x <= 21:
            return 22
        if x <= 25:
            return 21
        return 20

    interior: set[tuple[int, int]] = set()
    for x, y in moss_mask:
        if (
            (x - 1, y) not in moss_mask
            or (x + 1, y) not in moss_mask
            or (x, y - 1) not in moss_mask
            or (x, y + 1) not in moss_mask
        ):
            put(img, x, y, fol[0])
        else:
            interior.add((x, y))

    # Base 3/4 top-down top plane and front vertical thickness of moss cushion
    for x, y in interior:
        ry = ridge_y(x)
        if y <= ry:
            if x <= 19 and y <= 19:
                put(img, x, y, fol[4])
            elif x >= 26 and y >= 16:
                put(img, x, y, fol[2])
            else:
                put(img, x, y, fol[3])
        elif y == ry + 1:
            put(img, x, y, fol[1] if x >= 24 else fol[2])
        else:
            if x <= 14 and y <= 24:
                put(img, x, y, fol[2])
            else:
                put(img, x, y, fol[1])

    # Organic moss tufts, highlights, and cushion clefts
    tuft_pixels = [
        # Upper-left lit tuft
        (6, 9, fol[5]), (7, 9, fol[6]), (8, 9, fol[5]), (9, 9, mos[4]), (10, 9, mos[3]),
        (7, 8, fol[6]), (8, 8, fol[5]), (9, 8, fol[5]), (10, 8, fol[5]), (11, 8, fol[4]),
        (5, 10, fol[5]), (6, 10, fol[6]), (7, 10, fol[5]), (8, 10, fol[5]), (9, 10, fol[4]),
        (5, 11, fol[5]), (6, 11, fol[5]),
        # Left outer tuft
        (3, 14, fol[6]), (4, 14, fol[5]), (3, 15, fol[5]), (4, 15, fol[5]),
        (3, 16, fol[5]), (4, 16, fol[4]), (3, 17, fol[4]), (4, 18, fol[3]),
        # Lit moss cushion visible through strap loop
        (8, 13, fol[5]), (9, 13, fol[5]), (8, 14, mos[4]), (9, 14, fol[5]),
        (7, 15, fol[4]), (8, 15, fol[4]), (9, 15, fol[4]), (10, 15, fol[3]),
        # Front-left and front-mid overhang tufts
        (4, 19, fol[4]), (5, 19, fol[5]), (6, 19, fol[4]),
        (16, 21, fol[4]), (17, 21, fol[4]), (18, 21, fol[4]), (19, 21, mos[3]),
        # Right-back and right-lower moss tufts
        (21, 8, fol[5]), (22, 8, fol[5]), (22, 9, fol[4]), (23, 9, fol[5]), (24, 10, mos[3]),
        (25, 17, fol[4]), (26, 17, fol[4]), (27, 17, fol[3]), (26, 18, fol[3]),
        # Front skirt volume details
        (5, 22, fol[3]), (9, 23, fol[3]), (10, 23, fol[3]),
        (7, 23, fol[1]), (7, 24, fol[1]), (12, 24, fol[1]), (12, 25, fol[1]),
        (18, 24, fol[1]), (18, 25, fol[1]),
    ]
    for x, y, col in tuft_pixels:
        if (x, y) in interior:
            put(img, x, y, col)

    # Cast shadow on moss beneath flask, neck, cork, and draped strap
    shadow_dark = [
        (13, 19), (14, 19), (15, 19), (19, 19), (20, 19), (21, 19), (22, 19),
        (19, 20), (20, 20), (21, 20),
        (23, 17), (24, 17), (25, 18), (27, 16), (28, 16),
    ]
    shadow_mid = [
        (22, 20), (23, 18), (24, 18), (26, 18), (28, 17),
        (5, 20), (6, 21), (7, 21), (8, 22), (9, 22),
        (10, 23), (11, 23), (13, 23), (14, 23), (15, 23), (16, 23), (17, 23),
        (7, 12), (8, 12),
    ]
    for x, y in shadow_dark:
        if (x, y) in interior:
            put(img, x, y, fol[1])
    for x, y in shadow_mid:
        if (x, y) in interior:
            put(img, x, y, fol[2])


def draw_draped_strap_loop(img: Image.Image) -> None:
    ced = PALETTE["cedar"]

    # Leather carrying strap loop resting flat on left & front-left of moss cushion
    strap_body: dict[tuple[int, int], str] = {}

    # Upper strap curve emerging from behind top-left of flask
    for x in range(9, 12):
        strap_body[(x, 9)] = ced[5]
    strap_body[(7, 10)] = ced[6]
    strap_body[(8, 10)] = ced[6]
    strap_body[(9, 10)] = ced[4]
    strap_body[(6, 11)] = ced[6]
    strap_body[(7, 11)] = ced[4]
    strap_body[(5, 12)] = ced[6]
    strap_body[(6, 12)] = ced[4]

    # Left turn across moss
    for y in range(13, 18):
        strap_body[(4, y)] = ced[6] if y <= 14 else ced[5]
        strap_body[(5, y)] = ced[4]

    # Lower front sweep returning to bottom of flask harness
    strap_body[(5, 18)] = ced[5]
    strap_body[(6, 18)] = ced[4]
    strap_body[(6, 19)] = ced[5]
    strap_body[(7, 19)] = ced[5]
    strap_body[(8, 19)] = ced[4]

    for x in range(8, 13):
        strap_body[(x, 20)] = ced[5]
    for x in range(13, 18):
        strap_body[(x, 20)] = ced[4] if x <= 14 else ced[3]
    strap_body[(18, 20)] = ced[2]

    for x in range(10, 14):
        strap_body[(x, 21)] = ced[4]
    for x in range(14, 17):
        strap_body[(x, 21)] = ced[3]
    strap_body[(17, 21)] = ced[2]

    # Material-specific dark cedar outline around strap loop
    body_coords = set(strap_body.keys())
    for x, y in body_coords:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_coords:
                put(img, nx, ny, ced[0])

    for (x, y), col in strap_body.items():
        put(img, x, y, col)


def draw_leather_flask_and_cork(img: Image.Image) -> None:
    wod = PALETTE["wood"]
    flw = PALETTE["floorwood"]
    ced = PALETTE["cedar"]
    stw = PALETTE["straw"]
    crm = PALETTE["cream"]

    # Flask leather interior columns: x -> (y_top_interior, y_bot_interior)
    interior_cols: dict[int, tuple[int, int]] = {
        12: (7, 17),
        13: (7, 17),
        14: (6, 18),
        15: (6, 18),
        16: (6, 18),
        17: (6, 18),
        18: (6, 18),
        19: (6, 18),
        20: (6, 18),
        21: (7, 17),
        22: (8, 16),
        23: (10, 15),
        24: (10, 15),
        25: (9, 16),
    }

    flask_interior: set[tuple[int, int]] = set()
    for x, (y1, y2) in interior_cols.items():
        for y in range(y1, y2 + 1):
            flask_interior.add((x, y))

    # Airtight dark leather outline (wood[0]) around flask body, neck, and flared lip
    for x, y in flask_interior:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in flask_interior:
                put(img, nx, ny, wod[0])

    # Shade 3/4 top-down brown leather flask body (top plane y=6..11, ridge y=12, front wall y=13..18)
    for x, y in sorted(flask_interior):
        if x <= 22:
            welt_y = 11 if x in (12, 21, 22) else 12
            if y < welt_y:
                # Lit top plane of flat leather canteen
                if x <= 16 and y <= 8:
                    put(img, x, y, flw[4])
                elif x <= 19 and y <= 10:
                    put(img, x, y, flw[3])
                elif x >= 21:
                    put(img, x, y, flw[2])
                else:
                    put(img, x, y, flw[3] if x <= 18 else flw[2])
            elif y == welt_y:
                # Stitched leather edge welt separating top plane and front gusset wall
                put(img, x, y, flw[4] if (x % 2 == 0 and x <= 19) else flw[2])
            else:
                # Vertical front gusset wall showing depth
                if y == welt_y + 1:
                    put(img, x, y, flw[2] if x <= 15 else flw[1])
                elif y <= 16:
                    put(img, x, y, flw[1] if x <= 18 else wod[2])
                else:
                    put(img, x, y, wod[2] if x <= 17 else wod[1])
        elif x in (23, 24):
            # Narrow cylindrical bottle neck
            neck_shades = {10: flw[4], 11: flw[3], 12: flw[3], 13: flw[2], 14: flw[1], 15: wod[2]}
            put(img, x, y, neck_shades[y])
        elif x == 25:
            # Flared bottle mouth collar
            lip_shades = {
                9: flw[5],
                10: flw[4],
                11: flw[4],
                12: flw[3],
                13: flw[2],
                14: flw[1],
                15: flw[1],
                16: wod[2],
            }
            put(img, x, y, lip_shades[y])

    # Top-left leather specular sheen & subtle leather grain on flask body
    put(img, 13, 7, flw[5])
    put(img, 14, 7, flw[5])
    put(img, 15, 7, flw[5])
    put(img, 13, 8, flw[5])
    put(img, 14, 9, flw[4])
    put(img, 15, 9, flw[4])
    put(img, 13, 14, flw[2])
    put(img, 14, 15, flw[1])

    # Dark inner mouth crease at x=26 separating flared leather rim from pale cork
    put(img, 26, 9, wod[0])
    put(img, 26, 10, wod[0])
    for y in range(11, 15):
        put(img, 26, y, wod[1])
    put(img, 26, 15, wod[0])
    put(img, 26, 16, wod[0])

    # Clearly visible cylindrical tan cork stopper jutting out on the right (x=27..30, y=10..15)
    hspan(img, 27, 29, 10, stw[0])
    hspan(img, 27, 29, 15, stw[0])
    for y in range(11, 15):
        put(img, 30, y, stw[0])

    # Cork top plane, porous grain, and shaded underside
    put(img, 27, 11, crm[5])
    put(img, 28, 11, stw[5])
    put(img, 29, 11, stw[4])

    put(img, 27, 12, stw[4])
    put(img, 28, 12, stw[3])
    put(img, 29, 12, stw[4])

    put(img, 27, 13, stw[3])
    put(img, 28, 13, stw[3])
    put(img, 29, 13, stw[2])

    put(img, 27, 14, stw[2])
    put(img, 28, 14, stw[2])
    put(img, 29, 14, stw[1])

    # Harness strap band wrapping tightly across flask top plane and down front wall (x=16..19)
    hspan(img, 16, 19, 5, ced[0])
    for y in range(6, 20):
        put(img, 16, y, ced[0])
        put(img, 19, y, ced[0])

    # Strap across top plane (y=6..11)
    for y in range(6, 12):
        put(img, 17, y, ced[6] if y <= 8 else ced[5])
        put(img, 18, y, ced[5] if y <= 7 else ced[4])

    # Strap bending over front ridge (y=12)
    put(img, 17, 12, ced[6])
    put(img, 18, 12, ced[5])

    # Strap descending down front vertical wall into lower draped loop (y=13..19)
    front_strap = {
        13: (ced[4], ced[3]),
        14: (ced[4], ced[3]),
        15: (ced[3], ced[3]),
        16: (ced[3], ced[2]),
        17: (ced[2], ced[2]),
        18: (ced[2], ced[1]),
        19: (ced[2], ced[2]),
    }
    for y, (c1, c2) in front_strap.items():
        put(img, 17, y, c1)
        put(img, 18, y, c2)


def validate_sprite(img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"Expected size (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_moss_mound(img)
    draw_draped_strap_loop(img)
    draw_leather_flask_and_cork(img)

    validate_sprite(img)
    out_path = os.path.join(out_dir, "fa-cave-moss-flask-cache.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()