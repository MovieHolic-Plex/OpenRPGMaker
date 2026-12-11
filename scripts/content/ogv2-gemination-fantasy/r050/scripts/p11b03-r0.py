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


def get_allowed_rgb_set():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def validate_image(img, allowed_rgb):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255.")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette.")


def draw_chanterelle_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Ramps: pale limestone cap ("concrete"), squat dark iron legs ("kuro"), soft contact shadow ("pavement")
    c = [hex_to_rgba(h) for h in PALETTE["concrete"]]
    k = [hex_to_rgba(h) for h in PALETTE["kuro"]]
    p = [hex_to_rgba(h) for h in PALETTE["pavement"]]

    def put(x, y, color):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    def put_row(y, x_start, colors):
        for i, col in enumerate(colors):
            put(x_start + i, y, col)

    # 1. Soft opaque contact shadows under the three squat iron feet (shifted +1px down-right for top-left light)
    # Rear-center foot shadow
    put(19, 24, p[1])
    put(13, 25, p[1])
    put(18, 25, p[0])
    put(19, 25, p[1])
    for x in range(15, 19):
        put(x, 26, p[0])
    put(14, 26, p[1])
    put(19, 26, p[1])

    # Front-left foot shadow
    put(9, 26, p[1])
    put(3, 27, p[1])
    put(8, 27, p[0])
    put(9, 27, p[1])
    for x in range(5, 9):
        put(x, 28, p[0])
    put(4, 28, p[1])
    put(9, 28, p[1])

    # Front-right foot shadow
    put(29, 26, p[1])
    put(23, 27, p[1])
    put(28, 27, p[0])
    put(29, 27, p[1])
    for x in range(25, 29):
        put(x, 28, p[0])
    put(24, 28, p[1])
    put(29, 28, p[1])

    # 2. Three short squat dark iron legs (drawn before stone cap so cap underside cleanly overlaps leg mounts)
    # Rear-center iron leg (recessed in 3/4 depth, shaded under cap overhang)
    put_row(19, 14, [k[0], k[0], k[0], k[0]])
    put_row(20, 14, [k[0], k[1], k[1], k[0]])
    put_row(21, 14, [k[0], k[2], k[1], k[0]])
    put_row(22, 14, [k[0], k[2], k[1], k[0]])
    put_row(23, 13, [k[0], k[3], k[2], k[1], k[1], k[0]])
    put_row(24, 13, [k[0], k[2], k[2], k[1], k[1], k[0]])
    put_row(25, 14, [k[0], k[0], k[0], k[0]])

    # Front-left squat iron leg (splayed slightly left with flared forged foot)
    put_row(16, 5, [k[0], k[0], k[0], k[0]])
    put_row(17, 5, [k[0], k[1], k[1], k[0]])
    put_row(18, 5, [k[0], k[2], k[1], k[1], k[0]])
    put_row(19, 5, [k[0], k[3], k[2], k[1], k[0]])
    put_row(20, 5, [k[0], k[4], k[3], k[1], k[0]])
    put_row(21, 5, [k[0], k[4], k[2], k[1], k[0]])
    put_row(22, 4, [k[0], k[4], k[3], k[2], k[0]])
    put_row(23, 4, [k[0], k[4], k[3], k[1], k[0]])
    put_row(24, 4, [k[0], k[3], k[2], k[1], k[0]])
    put_row(25, 3, [k[0], k[5], k[4], k[2], k[1], k[0]])
    put_row(26, 3, [k[0], k[3], k[2], k[1], k[1], k[0]])
    put_row(27, 4, [k[0], k[0], k[0], k[0]])

    # Front-right squat iron leg (splayed slightly right, shaded darker on right side)
    put_row(16, 23, [k[0], k[0], k[0], k[0]])
    put_row(17, 23, [k[0], k[1], k[1], k[0]])
    put_row(18, 22, [k[0], k[2], k[1], k[1], k[0]])
    put_row(19, 22, [k[0], k[3], k[2], k[1], k[0]])
    put_row(20, 22, [k[0], k[3], k[2], k[1], k[0]])
    put_row(21, 22, [k[0], k[3], k[2], k[1], k[0]])
    put_row(22, 23, [k[0], k[3], k[2], k[1], k[0]])
    put_row(23, 23, [k[0], k[3], k[2], k[1], k[0]])
    put_row(24, 23, [k[0], k[2], k[2], k[1], k[0]])
    put_row(25, 23, [k[0], k[4], k[3], k[2], k[2], k[0]])
    put_row(26, 23, [k[0], k[2], k[2], k[1], k[1], k[0]])
    put_row(27, 24, [k[0], k[0], k[0], k[0]])

    # 3. Broad scalloped pale limestone mushroom-cap seat with smooth underside
    # Column geometry for x in 3..28 (x=2 and x=29 handled as scalloped outer wing tips)
    y_top = {
        3: 7, 4: 7, 5: 6, 6: 6,
        7: 5, 8: 5, 9: 5, 10: 5, 11: 5, 12: 5,
        13: 4, 14: 4, 15: 4, 16: 4, 17: 4, 18: 4,
        19: 5, 20: 5, 21: 5, 22: 5, 23: 5, 24: 5,
        25: 6, 26: 6, 27: 7, 28: 7,
    }
    y_lip = {
        3: 11, 4: 12, 5: 12, 6: 13, 7: 13, 8: 13, 9: 14,
        10: 13, 11: 13, 12: 13,  # Chipped front-left edge notch
        13: 15, 14: 15, 15: 15, 16: 15, 17: 15, 18: 15,
        19: 14, 20: 14, 21: 14, 22: 14,
        23: 13, 24: 13, 25: 13, 26: 12, 27: 12, 28: 11,
    }
    y_bot = {
        3: 14, 4: 15, 5: 16, 6: 16, 7: 17, 8: 17,
        9: 18, 10: 18, 11: 18,
        12: 19, 13: 19, 14: 19, 15: 19, 16: 19, 17: 19, 18: 19, 19: 19,
        20: 18, 21: 18, 22: 18,
        23: 17, 24: 17, 25: 16, 26: 16, 27: 15, 28: 14,
    }

    for x in range(3, 29):
        yt = y_top[x]
        yl = y_lip[x]
        yb = y_bot[x]

        # Top outline and bottom underside outline
        put(x, yt, c[0])
        put(x, yb, c[0])

        # Flat pale limestone top seat surface
        for y in range(yt + 1, yl + 1):
            diag = (x - 3) + (y - 5) * 1.3
            if diag < 14.5:
                col = c[6]
            elif diag < 25.5:
                col = c[5]
            else:
                col = c[4]

            # Bright top-left lit rim bevel along front edge
            if y == yl:
                if x <= 16:
                    col = c[6]
                elif x <= 23:
                    col = c[5]
                else:
                    col = c[4]
            put(x, y, col)

        # Smooth carved stone underside (pure horizontal/curved form shading, zero gill stripes)
        for y in range(yl + 1, yb):
            if y == yb - 1:
                col = c[2] if x <= 9 else c[1]
            else:
                if x <= 11:
                    col = c[3]
                elif x <= 20:
                    col = c[2]
                else:
                    col = c[1]
            put(x, y, col)

    # Scalloped outer left & right wing lobes (pinched in 1px at y=10 for organic scalloped silhouette)
    for y in (8, 9, 11, 12, 13):
        put(2, y, c[0])
        put(29, y, c[0])
    # Pinch outline at y=10
    put(3, 10, c[0])
    put(28, 10, c[0])

    # Shallow central chanterelle seat depression (concave shading: top-left inner slope shaded, bottom-right lit)
    for x in range(13, 18):
        put(x, 8, c[4])
    put(14, 8, c[3])
    put(15, 8, c[3])
    put(12, 9, c[4])
    put(13, 9, c[4])
    for x in range(14, 18):
        put(x, 9, c[5])
    put(18, 9, c[6])
    put(13, 10, c[5])
    put(14, 10, c[5])
    for x in range(15, 19):
        put(x, 10, c[6])

    # Subtle pale radial chanterelle grooves on the flat top plane leading toward scalloped lobes
    # Back scallop valley creases
    put(11, 6, c[4])
    put(12, 7, c[5])
    put(20, 6, c[4])
    put(19, 7, c[4])

    # Left & right side scallop creases toward y=10 pinch
    for x, y in ((10, 9), (8, 10), (6, 10), (4, 10)):
        put(x, y, c[4])
    put(6, 11, c[6])
    put(8, 11, c[6])

    for x, y in ((20, 9), (22, 10), (24, 10), (26, 10)):
        put(x, y, c[4])
    put(22, 11, c[5])
    put(24, 11, c[5])

    # Subtle front-right top radial crease
    put(19, 12, c[4])
    put(20, 13, c[4])
    put(19, 13, c[6])

    # Chipped front-left edge exposing pale radial grooves above the smooth underside
    put(13, 11, c[4])
    put(12, 12, c[4])
    put(13, 12, c[6])
    put(11, 12, c[6])

    # Angled chip fracture at x=10..13, y=13..14
    put(10, 13, c[3])  # Left shadow wall of chip
    put(10, 14, c[3])
    put(11, 13, c[6])  # Bright exposed pale stone facet
    put(11, 14, c[5])
    put(12, 13, c[4])  # Exposed pale radial groove inside chip
    put(12, 14, c[6])  # Highlighted groove ridge inside chip
    put(13, 13, c[5])
    put(13, 14, c[4])  # Right step of chip returning to front lip

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = get_allowed_rgb_set()
    sprite_id = "fa-cavern-chanterelle-stool"
    img = draw_chanterelle_stool()

    if img.size != (32, 32):
        raise ValueError(f"Expected size (32, 32), got {img.size}")

    validate_image(img, allowed_rgb)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()