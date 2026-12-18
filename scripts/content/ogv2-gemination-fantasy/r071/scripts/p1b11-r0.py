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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def draw_bark_braid_hamper():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    _ = ImageDraw.Draw(img)

    straw = PAL["straw"]
    bark = PAL["floorwood"]
    cavity = PAL["darkwood"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the squat basket (shifted slightly bottom-right)
    cx_sh, cy_sh, rx_sh, ry_sh = 16.3, 27.7, 11.8, 2.5
    for y in range(25, 31):
        for x in range(3, 29):
            d = ((x - cx_sh) / rx_sh) ** 2 + ((y - cy_sh) / ry_sh) ** 2
            if d <= 1.0:
                put(px, x, y, shadow[0] if d < 0.62 else shadow[1])

    # 2. Squat oval braided basket body (y = 14..28)
    body_spans = {
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (11, 20),
    }

    for y in range(14, 29):
        xl, xr = body_spans[y]
        next_xl, next_xr = body_spans.get(y + 1, (32, -1))
        for x in range(xl, xr + 1):
            is_outline = (
                x == xl
                or x == xr
                or y == 28
                or x < next_xl
                or x > next_xr
            )
            if is_outline:
                put(px, x, y, straw[0])
            else:
                u = (x - xl) / max(1.0, float(xr - xl))
                if u < 0.13:
                    base = 3
                elif u < 0.40:
                    base = 4
                elif u < 0.66:
                    base = 3
                elif u < 0.85:
                    base = 2
                else:
                    base = 1

                if y >= 26:
                    base = max(1, base - 1)

                # Braided coil weave texture across rows
                band = (y - 16) // 3
                row_mod = (y - 16) % 3
                phase = (x + band * 2) % 4

                idx = base
                if row_mod == 0:
                    if phase in (1, 2) and u < 0.72:
                        idx = min(5, base + 1)
                    elif phase == 0:
                        idx = max(1, base - 1)
                elif row_mod == 1:
                    if phase == 3:
                        idx = max(1, base - 1)
                    elif phase == 1 and 0.14 <= u <= 0.36:
                        idx = min(5, base + 1)
                else:
                    idx = max(1, base - 1)
                    if phase == 2 and u < 0.55:
                        idx = base

                put(px, x, y, straw[idx])

    # 3. Back braided rim & dark interior cavity (y = 8..15)
    def rim_braid_shade(x, y):
        u = (x - 2) / 27.0
        if u < 0.36:
            b = 4
        elif u < 0.68:
            b = 3
        elif u < 0.86:
            b = 2
        else:
            b = 1
        twist = (x + y) % 3
        if twist == 0 and u < 0.75:
            b = min(5, b + 1)
        elif twist == 2:
            b = max(1, b - 1)
        return straw[b]

    # y = 8: top outer outline of back rim
    hspan(px, 8, 9, 22, straw[0])

    # y = 9
    hspan(px, 9, 6, 8, straw[0])
    for x in range(9, 23):
        put(px, x, 9, rim_braid_shade(x, 9))
    hspan(px, 9, 23, 25, straw[0])

    # y = 10
    hspan(px, 10, 4, 5, straw[0])
    for x in range(6, 10):
        put(px, x, 10, rim_braid_shade(x, 10))
    hspan(px, 10, 10, 21, straw[0])
    for x in range(22, 26):
        put(px, x, 10, rim_braid_shade(x, 10))
    hspan(px, 10, 26, 27, straw[0])

    # y = 11
    put(px, 3, 11, straw[0])
    for x in range(4, 7):
        put(px, x, 11, rim_braid_shade(x, 11))
    hspan(px, 11, 7, 9, straw[0])
    for x in range(10, 22):
        put(px, x, 11, cavity[0] if x < 18 else cavity[1])
    hspan(px, 11, 22, 24, straw[0])
    for x in range(25, 28):
        put(px, x, 11, rim_braid_shade(x, 11))
    put(px, 28, 11, straw[0])

    # y = 12..13
    for y in (12, 13):
        put(px, 2, y, straw[0])
        for x in (3, 4):
            put(px, x, y, rim_braid_shade(x, y))
        if y == 12:
            hspan(px, y, 5, 6, straw[0])
            for x in range(7, 25):
                put(px, x, y, cavity[0] if x < 20 else cavity[1])
            hspan(px, y, 25, 26, straw[0])
        else:
            put(px, 5, y, straw[0])
            for x in range(6, 26):
                put(px, x, y, cavity[0] if x < 21 else cavity[1])
            put(px, 26, y, straw[0])
        for x in (27, 28):
            put(px, x, y, rim_braid_shade(x, y))
        put(px, 29, y, straw[0])

    # y = 14..15 cavity base before bark curls
    for x in range(6, 26):
        put(px, x, 14, cavity[0] if x < 21 else cavity[1])
    for x in range(8, 24):
        put(px, x, 15, cavity[0])

    # 4. Three wide curls of cinnamon-brown bark cresting above the rim
    # Helper to paint row strings mapped to bark ramp indices ('0'..'5', '.' = skip)
    def paint_rows(x0, y0, rows):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(px, x0 + dx, y0 + dy, bark[int(ch)])

    # 4a. Left wide bark curl (x = 5..12, y = 5..16)
    left_curl = [
        ".000000.",  # y = 5
        "0554430.",  # y = 6: bright arched back edge of curl
        "05001420",  # y = 7: dark hollow scroll center + inner curl tip
        "04543020",  # y = 8: front curled lip + spiral seam gap
        "03443120",  # y = 9: cylindrical bark body + overlap seam
        "03443110",  # y = 10
        "03234110",  # y = 11: horizontal bark lenticel grain
        "03443110",  # y = 12
        ".0343110",  # y = 13: tapers slightly into rim corner leaving dark cavity sliver
        ".0342110",  # y = 14
        ".0332110",  # y = 15
        ".0232110",  # y = 16
    ]
    paint_rows(5, 5, left_curl)

    # 4b. Right wide bark curl (x = 19..26, y = 6..16)
    right_curl = [
        ".000000.",  # y = 6
        "0454330.",  # y = 7: top curled edge
        "04410030",  # y = 8: inner scroll tongue + dark hollow center
        "03044320",  # y = 9: spiral split + front curled lip
        "03143210",  # y = 10: vertical bark sheet seam + lit outer wrap
        "03141210",  # y = 11: bark grain fleck
        "02133210",  # y = 12
        "0214320.",  # y = 13: tapers slightly at right corner
        "0213210.",  # y = 14
        "0213210.",  # y = 15
        "0212210.",  # y = 16
    ]
    paint_rows(19, 6, right_curl)

    # 4c. Center tallest wide bark curl (x = 11..19, y = 3..16)
    center_curl = [
        ".0000000.",  # y = 3
        "05554430.",  # y = 4: highest cresting cinnamon curl rim
        "050014030",  # y = 5: deep hollow scroll core + inner curled edge
        "045543020",  # y = 6: bright rolled front lip + right curl split
        "034434120",  # y = 7: bark flap catchlight + seam shadow
        "034434120",  # y = 8
        "033433120",  # y = 9: bark grain
        "034223120",  # y = 10: horizontal cinnamon bark lenticel
        "034434110",  # y = 11
        "035433110",  # y = 12: warm highlight fleck
        "034323110",  # y = 13
        "034332110",  # y = 14
        "023322110",  # y = 15
        "023322110",  # y = 16
    ]
    paint_rows(11, 3, center_curl)

    # 5. Front braided rim collar overlapping the bases of the bark curls (y = 14..19)
    # y = 14 side corners
    put(px, 2, 14, straw[0])
    for x in (3, 4, 5):
        put(px, x, 14, rim_braid_shade(x, 14))
    put(px, 6, 14, straw[0])

    put(px, 25, 14, straw[0])
    for x in (26, 27, 28):
        put(px, x, 14, rim_braid_shade(x, 14))
    put(px, 29, 14, straw[0])

    # y = 15
    put(px, 2, 15, straw[0])
    put(px, 3, 15, straw[0])
    for x in (4, 5, 6):
        put(px, x, 15, rim_braid_shade(x, 15))
    hspan(px, 15, 7, 10, straw[0])

    hspan(px, 15, 21, 24, straw[0])
    for x in (25, 26, 27):
        put(px, x, 15, rim_braid_shade(x, 15))
    put(px, 28, 15, straw[0])
    put(px, 29, 15, straw[0])

    # y = 16
    hspan(px, 16, 3, 4, straw[0])
    for x in range(5, 11):
        put(px, x, 16, rim_braid_shade(x, 16))
    hspan(px, 16, 11, 20, straw[0])
    for x in range(21, 27):
        put(px, x, 16, rim_braid_shade(x, 16))
    hspan(px, 16, 27, 28, straw[0])

    # y = 17
    hspan(px, 17, 5, 7, straw[0])
    for x in range(8, 24):
        put(px, x, 17, rim_braid_shade(x, 17))
    hspan(px, 17, 24, 26, straw[0])

    # y = 18
    hspan(px, 18, 8, 10, straw[0])
    for x in range(11, 21):
        put(px, x, 18, rim_braid_shade(x, 18))
    hspan(px, 18, 21, 23, straw[0])

    # y = 19: bottom outline of front center braided rim
    hspan(px, 19, 11, 20, straw[0])

    # Under-rim 1px cast shadow onto the basket body
    rim_bottom = {
        4: 16,
        5: 17, 6: 17, 7: 17,
        8: 18, 9: 18, 10: 18,
        11: 19, 12: 19, 13: 19, 14: 19, 15: 19,
        16: 19, 17: 19, 18: 19, 19: 19, 20: 19,
        21: 18, 22: 18, 23: 18,
        24: 17, 25: 17, 26: 17,
        27: 16,
    }
    for x, ry in rim_bottom.items():
        put(px, x, ry + 1, straw[2] if x < 16 else straw[1])

    # 6. One loose cinnamon-brown bark strip bending down over the front rim (y = 15..26)
    # Soft drop shadow cast by the hanging strip onto the basket weave (right/bottom)
    strip_shadow_coords = [
        (20, 19), (20, 20), (21, 21), (21, 22),
        (22, 23), (22, 24), (22, 25), (19, 27), (20, 27),
    ]
    for sx, sy in strip_shadow_coords:
        put(px, sx, sy, straw[1])

    loose_strip = [
        "02320...",  # y = 15: tucked inside behind front rim
        "045430..",  # y = 16: rising over inner rim edge
        "055430..",  # y = 17: bright top crest bending over the rim
        "044320..",  # y = 18: curving downward over front of rim
        ".03210..",  # y = 19: slight shadow crease under rim lip
        ".03320..",  # y = 20: draping down front weave
        ".043320.",  # y = 21: gentle S-bend downward
        "..04430.",  # y = 22
        "..044320",  # y = 23
        "..055430",  # y = 24: lower tip curling outward catching top-left light
        "...04520",  # y = 25: upturned curl edge
        "....000.",  # y = 26: bottom tip outline
    ]
    paint_rows(14, 15, loose_strip)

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
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-bark-braid-hamper": ((32, 32), draw_bark_braid_hamper()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()