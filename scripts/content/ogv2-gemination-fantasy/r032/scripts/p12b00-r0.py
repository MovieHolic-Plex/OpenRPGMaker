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
ALLOWED_RGB = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def draw_pack_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, color):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    red = RAMPS["red"]
    cream = RAMPS["cream"]
    wood = RAMPS["wood"]
    yellow = RAMPS["yellow"]
    steel = RAMPS["steel"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Soft opaque contact shadow below and slightly bottom-right of the upright barrel
    for y in range(24, 31):
        for x in range(6, 29):
            d = ((x - 16.5) / 11.5) ** 2 + ((y - 27.2) / 3.2) ** 2
            if d <= 0.72:
                put(x, y, asphalt[0])
            elif d <= 1.0:
                put(x, y, pavement[1])

    # Column geometry tables (strict 3/4 top-down ellipse curves centered at x = 15.5)
    top_y = {}
    rim_y = {}
    cap_bot_y = {}
    for x in range(4, 28):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            t, r = 2, 11
        elif dx <= 7.5:
            t, r = 3, 10
        elif dx <= 9.5:
            t, r = 4, 9
        elif dx <= 10.5:
            t, r = 5, 8
        else:
            t, r = 6, 7
        top_y[x] = t
        rim_y[x] = r
        cap_bot_y[x] = r + 3

    bot_y = {}
    for x in range(5, 27):
        dx = abs(x - 15.5)
        if dx <= 3.5:
            bot_y[x] = 28
        elif dx <= 6.5:
            bot_y[x] = 27
        elif dx <= 8.5:
            bot_y[x] = 26
        elif dx <= 9.5:
            bot_y[x] = 25
        else:
            bot_y[x] = 24

    # 2. Squat birchwood barrel body (bowed belly at y = 14..21) and bottom steel chime hoop
    lenticels = {
        (11, 16), (12, 16),
        (7, 20), (8, 20),
        (17, 15), (18, 15),
        (13, 23), (14, 23),
        (22, 17), (23, 17),
    }

    for x in range(5, 27):
        y_start = cap_bot_y[x] + 1
        y_hoop_top = bot_y[x] - 2

        if x == 5:
            base_s = 3
        elif x == 6:
            base_s = 4
        elif 7 <= x <= 11:
            base_s = 5
        elif 12 <= x <= 16:
            base_s = 4
        elif 17 <= x <= 20:
            base_s = 3
        elif 21 <= x <= 23:
            base_s = 2
        else:
            base_s = 1

        for y in range(y_start, y_hoop_top):
            # Side outline on the upper neck and lower taper where x=4,27 belly isn't active
            if (x in (5, 26)) and not (14 <= y <= 21):
                put(x, y, cream[0])
                continue

            s = base_s
            # Specular highlight on upper-left birchwood belly
            if x in (8, 9, 10) and 16 <= y <= 20 and not (x == 9 and y != 18):
                s = 6
            # Subtle vertical birchwood stave joints
            if x in (9, 15, 21) and not (x == 9 and y == 18):
                s = max(1, s - 1)
            # Horizontal birch bark lenticel flecks
            if (x, y) in lenticels:
                s = max(1, s - 1)
            # Overhang shadow directly under the fitted red cap
            if y == y_start:
                s = max(1, s - 2)
            # Lower-right ambient shading just above chime hoop
            elif y == y_hoop_top - 1 and x >= 16:
                s = max(1, s - 1)

            put(x, y, cream[s])

        # Bottom steel chime hoop
        yb = bot_y[x]
        if x in (5, 26):
            for yh in range(y_hoop_top, yb + 1):
                put(x, yh, steel[0])
        else:
            # Upper hoop bevel
            if x in (6, 7):
                u_col, m_col = steel[2], steel[3]
            elif 8 <= x <= 11:
                u_col, m_col = steel[3], steel[5]
            elif 12 <= x <= 16:
                u_col, m_col = steel[2], steel[4]
            elif 17 <= x <= 20:
                u_col, m_col = steel[1], steel[3]
            elif 21 <= x <= 23:
                u_col, m_col = steel[0], steel[2]
            else:
                u_col, m_col = steel[0], steel[1]

            put(x, y_hoop_top, u_col)
            put(x, yb - 1, m_col)
            put(x, yb, steel[0])

    # Bowed barrel belly side outlines at x = 4 and x = 27
    for y in range(14, 22):
        put(4, y, cream[0])
        put(27, y, cream[0])

    # Small metallic rivets on bottom hoop
    put(10, bot_y[10] - 1, steel[6])
    put(18, bot_y[18] - 1, steel[4])

    # 3. Fitted red cap (top plane clearly visible from above + overlapping fitted rim skirt)
    in_top = {}
    in_bot = {}
    for x in range(6, 26):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            in_top[x], in_bot[x] = 4, 10
        elif dx <= 7.5:
            in_top[x], in_bot[x] = 5, 9
        else:
            in_top[x], in_bot[x] = 6, 8

    for x in range(4, 28):
        ty = top_y[x]
        ry = rim_y[x]
        cby = cap_bot_y[x]

        for y in range(ty, cby + 1):
            # Material silhouette & bottom lip outline in red[0]
            if y == ty or y == cby or x in (4, 27):
                put(x, y, red[0])
            elif y == ry:
                # Lit convex front ridge separating top plane from vertical skirt
                if 7 <= x <= 13:
                    put(x, y, red[5])
                elif x in (5, 6) or 14 <= x <= 18:
                    put(x, y, red[4])
                elif 19 <= x <= 23:
                    put(x, y, red[3])
                else:
                    put(x, y, red[2])
            elif y > ry:
                # Vertical fitted cap skirt gripping the barrel mouth
                if x in (5, 6, 7):
                    put(x, y, red[3])
                elif 8 <= x <= 11:
                    put(x, y, red[4])
                elif 12 <= x <= 16:
                    put(x, y, red[3])
                elif 17 <= x <= 21:
                    put(x, y, red[2])
                else:
                    put(x, y, red[1])
            else:
                # Top circular plane of the cap (rolled outer rim + recessed inner flat)
                if 6 <= x <= 25 and in_top[x] <= y <= in_bot[x]:
                    if (y == in_top[x] and x <= 21) or (x == 6 and y <= 7):
                        # Top-left inner step shadow
                        put(x, y, red[2])
                    elif (y == in_bot[x] and 14 <= x <= 24) or (x == 25 and y >= 7):
                        # Bottom-right inner rim catchlight
                        put(x, y, red[4])
                    else:
                        # Top surface lit from top-left
                        if x + y <= 23:
                            put(x, y, red[4])
                        else:
                            put(x, y, red[3])
                else:
                    # Raised outer rolled rim of the cap
                    if x <= 14:
                        put(x, y, red[5])
                    elif x <= 21:
                        put(x, y, red[4])
                    else:
                        put(x, y, red[3])

    # 4. ONE diagonal leather strap wrapping across the front of the drum
    strap_top = {
        4: 12,
        5: 13,
        6: 14, 7: 14,
        8: 15, 9: 15,
        10: 16, 11: 16,
        12: 17, 13: 17, 14: 17,
        15: 18, 16: 18, 17: 18,
        18: 19, 19: 19, 20: 19,
        21: 20, 22: 20, 23: 20,
        24: 21, 25: 21, 26: 21,
    }

    # Subtle 1px drop shadow cast by the leather strap onto the birchwood staves
    for x in range(5, 25):
        sy = strap_top[x] + 5
        if x in bot_y and sy <= bot_y[x] - 3:
            put(x, sy, cream[2] if x <= 14 else cream[1])

    # Left wrap contour where thick leather strap bends around the upper-left barrel side
    for y in range(13, 16):
        put(3, y, wood[0])
    put(4, 12, wood[0])
    put(4, 13, wood[4])
    put(4, 14, wood[3])
    put(4, 15, wood[2])
    put(4, 16, wood[0])

    for x in range(5, 27):
        yt = strap_top[x]
        max_y = bot_y[x]
        for dy in range(5):
            y = yt + dy
            if y > max_y:
                continue
            if x == 26:
                put(x, y, wood[0])
            elif dy == 0 or dy == 4 or y == max_y:
                put(x, y, wood[0])
            elif dy == 1:
                if x in (8, 9):
                    put(x, y, wood[6])
                elif 7 <= x <= 17:
                    put(x, y, wood[5])
                elif x in (5, 6) or 18 <= x <= 21:
                    put(x, y, wood[4])
                else:
                    put(x, y, wood[3])
            elif dy == 2:
                if 7 <= x <= 14:
                    put(x, y, wood[4])
                elif x in (5, 6) or 15 <= x <= 20:
                    put(x, y, wood[3])
                else:
                    put(x, y, wood[2])
            else:
                if x <= 13:
                    put(x, y, wood[3])
                elif x <= 19:
                    put(x, y, wood[2])
                else:
                    put(x, y, wood[1])

    # Small punched adjustment holes on the strap
    put(13, strap_top[13] + 2, wood[1])
    put(16, strap_top[16] + 2, wood[1])

    # 5. Single small brass buckle low on the right side (angled rectangular frame + center prong)
    for y in range(19, 24):
        put(18, y, yellow[0])

    put(19, 18, yellow[0])
    put(19, 19, yellow[5])
    put(19, 20, yellow[4])
    put(19, 21, yellow[4])
    put(19, 22, yellow[3])
    put(19, 23, yellow[0])

    put(20, 18, yellow[0])
    put(20, 19, yellow[4])
    put(20, 20, wood[3])
    put(20, 21, yellow[4])
    put(20, 22, wood[2])
    put(20, 23, yellow[2])
    put(20, 24, yellow[0])

    put(21, 19, yellow[0])
    put(21, 20, yellow[4])
    put(21, 21, yellow[3])
    put(21, 22, yellow[3])
    put(21, 23, yellow[2])
    put(21, 24, yellow[0])

    for y in range(20, 24):
        put(22, y, yellow[0])

    return img


def verify_sprite(img, expected_size):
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_pack_drum()
    verify_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-camp-pack-drum.png"))


if __name__ == "__main__":
    main()