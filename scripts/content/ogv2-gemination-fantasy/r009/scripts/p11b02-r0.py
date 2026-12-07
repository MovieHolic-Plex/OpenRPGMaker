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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def ellipse_dist2(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def draw_acorn_cradle():
    """Draw 16x16 'fa-acorn-cradle': open scaly acorn cup bowl seen from 3/4 above
    with pale blanket inside, folded pink petal over the near lip, curled stem handle
    at the head, and two small curved twig rockers over a soft contact shadow."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cmap = {
        "s": PAL["pavement"][1],
        "S": PAL["pavement"][0],
        "D": PAL["darkwood"][0],
        "d": PAL["darkwood"][1],
        "t": PAL["wood"][3],
        "T": PAL["wood"][4],
        "H": PAL["wood"][5],
        "E": PAL["cedar"][5],
        "0": PAL["wood"][0],
        "1": PAL["wood"][1],
        "2": PAL["wood"][2],
        "3": PAL["wood"][3],
        "4": PAL["wood"][4],
        "5": PAL["cedar"][3],
        "6": PAL["cedar"][4],
        "7": PAL["cedar"][5],
        "c": PAL["cream"][3],
        "C": PAL["cream"][4],
        "B": PAL["cream"][5],
        "Q": PAL["cream"][6],
        "k": PAL["pink"][0],
        "p": PAL["pink"][1],
        "P": PAL["pink"][2],
        "M": PAL["pink"][3],
        "L": PAL["pink"][4],
        "F": PAL["pink"][5],
    }

    rows = [
        "................",
        ".EH..1111111....",
        "THd.174636451...",
        "H..175cCCCcc51..",
        "dT.16QQCBBBBC40.",
        ".dt17QBBBBLLC530",
        "..d06CBCCMLFL630",
        "...06374pLFFMp40",
        "...02635pMLMP420",
        "....02535pPk420.",
        "....0425242310..",
        ".....00121200...",
        "...H.t.T.T.t.T..",
        "...dHTtd.dTTtd..",
        "...sddDsssddDs..",
        "....SSSsssSSS...",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                draw.point((x, y), fill=cmap[ch])

    return img


def draw_spool_picnic_table():
    """Draw 32x32 'fa-spool-picnic-table': giant upright wooden thread spool table in
    strict 3/4 top-down view with a plain round wooden top (no dots/holes), thick
    wound raspberry yarn around its waist, and a checked picnic cloth draped over one edge."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    pink = PAL["pink"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    blue = PAL["blue"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow (z=0)
    for y in range(20, 32):
        for x in range(1, 31):
            d2 = ellipse_dist2(x, y, 16.0, 25.8, 13.5, 4.6)
            if d2 <= 0.72:
                px[x, y] = pavement[0]
            elif d2 <= 1.0:
                px[x, y] = pavement[1]

    # 2. Lower wooden spool flange (z=1)
    def in_lower_top(x, y):
        return ellipse_dist2(x, y, 15.5, 22.0, 12.6, 4.6) <= 1.0

    def in_lower_union(x, y):
        if in_lower_top(x, y):
            return True
        if abs(x - 15.5) <= 12.6 and 22.0 <= y <= 24.5:
            return True
        return ellipse_dist2(x, y, 15.5, 24.5, 12.6, 4.6) <= 1.0

    # Lower flange vertical cylindrical rim
    for y in range(17, 31):
        for x in range(2, 30):
            if in_lower_union(x, y) and not in_lower_top(x, y):
                is_edge = any(
                    not in_lower_union(x + dx, y + dy)
                    for dx, dy in ((-1, 0), (1, 0), (0, 1))
                )
                if is_edge:
                    px[x, y] = wood[1] if x <= 5 else wood[0]
                else:
                    u = (x - 15.5) / 12.6
                    if u < -0.65:
                        px[x, y] = cedar[3]
                    elif u < -0.22:
                        px[x, y] = cedar[4]
                    elif u < 0.16:
                        px[x, y] = cedar[3]
                    elif u < 0.50:
                        px[x, y] = wood[4]
                    elif u < 0.78:
                        px[x, y] = wood[3]
                    else:
                        px[x, y] = wood[2]

    # Lower flange upper visible ledge
    for y in range(16, 28):
        for x in range(2, 30):
            if in_lower_top(x, y):
                is_top_edge = any(
                    not in_lower_top(x + dx, y + dy)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_top_edge:
                    if y <= 22 or abs(x - 15.5) > 11.4:
                        px[x, y] = wood[1] if x < 15 else wood[0]
                    else:
                        if x <= 13:
                            px[x, y] = cedar[5]
                        elif x <= 19:
                            px[x, y] = cedar[4]
                        else:
                            px[x, y] = cedar[3]
                else:
                    sd2 = ellipse_dist2(x, y, 15.8, 21.8, 10.6, 3.7)
                    if sd2 <= 0.82:
                        px[x, y] = wood[1]
                    elif sd2 <= 1.0:
                        px[x, y] = wood[2]
                    else:
                        if x < 12:
                            px[x, y] = cedar[4]
                        elif x < 20:
                            px[x, y] = cedar[3]
                        else:
                            px[x, y] = wood[4]

    # 3. Thick raspberry yarn wound around the waist (z=2)
    for y in range(10, 26):
        for x in range(5, 27):
            curve = 2.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.0) ** 2))
            y_local = y - curve
            if not (10.5 <= y_local <= 21.6):
                continue

            pos = (y_local - 11.2) / 2.6
            coil_idx = int(math.floor(pos))
            t = pos - coil_idx

            # Scalloped profile per thick yarn strand
            hw = 9.6 if (0.18 <= t <= 0.80) else 8.6
            if abs(x - 15.5) > hw:
                continue

            u = (x - 15.5) / 9.6
            if -0.75 <= u < -0.15:
                base = 4
            elif u < -0.75:
                base = 3
            elif u < 0.25:
                base = 3
            elif u < 0.60:
                base = 2
            else:
                base = 1

            if t < 0.16 or t > 0.82:
                idx = max(0, base - 2)
            elif t < 0.45:
                idx = min(5, base + 1)
            elif t <= 0.68:
                idx = base
            else:
                idx = max(1, base - 1)

            # Twisted fiber ply texture
            if 0.18 <= t <= 0.78:
                twist = (x + coil_idx * 2 + (1 if t > 0.48 else 0)) % 5
                if twist == 0:
                    idx = max(1, idx - 1)

            # Cast shadow under upper tabletop flange
            y_uf_bot = 10.2 + 4.9 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.6) ** 2))
            if y <= y_uf_bot + 1.0:
                idx = 0
            elif y <= y_uf_bot + 2.0:
                idx = min(idx, 1)

            # Yarn waist outer and bottom contour outline
            if abs(x - 15.5) >= hw - 0.95:
                idx = 1 if x < 15 else 0
            if y_local >= 21.6 - 0.95:
                idx = 0

            px[x, y] = pink[idx]

    # Small loose tail of raspberry yarn resting on front-left lower flange
    yarn_tail = [
        (10, 24, pink[2]),
        (9, 24, pink[3]),
        (9, 25, pink[4]),
        (8, 25, pink[3]),
        (7, 25, pink[1]),
        (8, 26, pink[0]),
        (9, 26, pink[0]),
    ]
    for tx, ty, tc in yarn_tail:
        px[tx, ty] = tc

    # 4. Upper wooden flange / plain round tabletop (z=3)
    def in_upper_top(x, y):
        return ellipse_dist2(x, y, 15.5, 7.2, 12.6, 4.9) <= 1.0

    def in_upper_union(x, y):
        if in_upper_top(x, y):
            return True
        if abs(x - 15.5) <= 12.6 and 7.2 <= y <= 10.2:
            return True
        return ellipse_dist2(x, y, 15.5, 10.2, 12.6, 4.9) <= 1.0

    # Upper flange vertical cylindrical rim
    for y in range(2, 17):
        for x in range(2, 30):
            if in_upper_union(x, y) and not in_upper_top(x, y):
                is_edge = any(
                    not in_upper_union(x + dx, y + dy)
                    for dx, dy in ((-1, 0), (1, 0), (0, 1))
                )
                if is_edge:
                    px[x, y] = wood[1] if x <= 5 else wood[0]
                else:
                    u = (x - 15.5) / 12.6
                    if u < -0.65:
                        px[x, y] = cedar[3]
                    elif u < -0.20:
                        px[x, y] = cedar[5] if y <= 12 else cedar[4]
                    elif u < 0.18:
                        px[x, y] = cedar[3]
                    elif u < 0.52:
                        px[x, y] = wood[4]
                    elif u < 0.80:
                        px[x, y] = wood[3]
                    else:
                        px[x, y] = wood[2]

    # Plain round wooden top surface (strictly smooth wood grain, zero holes or dots)
    for y in range(1, 14):
        for x in range(2, 30):
            if in_upper_top(x, y):
                is_top_edge = any(
                    not in_upper_top(x + dx, y + dy)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_top_edge:
                    if y <= 7 or abs(x - 15.5) > 11.4:
                        lit_back = ((x - 15.5) + (y - 7.2) * 1.8) < 2.0
                        px[x, y] = wood[1] if lit_back else wood[0]
                    else:
                        if x <= 12:
                            px[x, y] = cedar[6]
                        elif x <= 18:
                            px[x, y] = cedar[5]
                        else:
                            px[x, y] = cedar[4]
                else:
                    if y <= 7 and x <= 17 and not in_upper_top(x - 1, y - 1):
                        px[x, y] = cedar[6]
                    else:
                        g = ((x - 15.5) / 12.6) * 0.55 + ((y - 7.2) / 4.9) * 0.45
                        if g < -0.25:
                            col = cedar[5]
                        elif g < 0.28:
                            col = cedar[4]
                        else:
                            col = cedar[3]

                        # Long smooth horizontal wood-grain streaks (no dots)
                        if y == 4 and 9 <= x <= 13:
                            col = cedar[6]
                        elif y == 5 and 8 <= x <= 16:
                            col = cedar[4]
                        elif y == 6 and 6 <= x <= 11:
                            col = cedar[5]
                        elif y == 7 and 5 <= x <= 14:
                            col = cedar[3]
                        elif y == 9 and 9 <= x <= 17:
                            col = cedar[3]

                        px[x, y] = col

    # 5. Checked picnic cloth draped over the front-right edge (z=4)
    def in_top_cloth(x, y):
        if not in_upper_top(x, y) or y <= 3:
            return False
        return x >= 18 and (x - 17.0) >= abs(y - 7.8) * 1.15

    # Subtle contact shadow from cloth onto tabletop wood
    for y in range(4, 13):
        for x in range(17, 29):
            if in_upper_top(x, y) and not in_top_cloth(x, y) and in_top_cloth(x + 1, y):
                px[x, y] = cedar[2]

    # Top-plane portion of checked cloth (foreshortened 2x1 checks)
    for y in range(4, 13):
        for x in range(18, 29):
            if not in_top_cloth(x, y):
                continue
            touches_bg = any(
                px[x + dx, y + dy][3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            is_inner_hem = not in_top_cloth(x - 1, y) or (
                y == 4 and not in_top_cloth(x, y - 1)
            )
            is_rim_fold = not in_upper_top(x, y + 1)

            if touches_bg:
                px[x, y] = blue[0] if x >= 26 else blue[1]
            elif is_inner_hem and not is_rim_fold:
                px[x, y] = blue[1]
            else:
                gx = (x // 2) % 2
                gy = y % 2
                if gx == 0 and gy == 0:
                    px[x, y] = white[6]
                elif gx != gy:
                    px[x, y] = blue[5]
                else:
                    px[x, y] = blue[4] if is_rim_fold else blue[3]

    # Vertical hanging portion of checked cloth over front-right rim
    drop_map = {
        19: 3,
        20: 5,
        21: 6,
        22: 8,
        23: 9,
        24: 8,
        25: 7,
        26: 6,
        27: 5,
        28: 4,
    }
    rim_y_map = {}
    bot_y_map = {}
    for x, drop in drop_map.items():
        rim_ys = [y for y in range(4, 14) if in_upper_top(x, y)]
        if rim_ys:
            ry = max(rim_ys)
            rim_y_map[x] = ry
            bot_y_map[x] = ry + drop

    # Cast shadow on wood rim & yarn waist just left/below the hanging cloth
    if 19 in rim_y_map:
        for y in range(rim_y_map[19] + 1, bot_y_map[19] + 1):
            if px[18, y][3] == 255:
                px[18, y] = wood[1]
    for x, by in bot_y_map.items():
        if by + 1 < 32 and px[x, by + 1][3] == 255:
            cur = px[x, by + 1]
            if cur in pink:
                px[x, by + 1] = pink[0]
            else:
                px[x, by + 1] = wood[0]

    # Paint hanging gingham cloth (2x2 checks with vertical fabric fold shading)
    for x, ry in rim_y_map.items():
        by = bot_y_map[x]
        for y in range(ry + 1, by + 1):
            left_out = (x - 1 not in bot_y_map) or (y > bot_y_map[x - 1] and not in_top_cloth(x - 1, y))
            right_out = (x + 1 not in bot_y_map) or (y > bot_y_map[x + 1] and not in_top_cloth(x + 1, y))
            bot_out = y == by

            if bot_out or right_out:
                px[x, y] = blue[0]
            elif left_out:
                px[x, y] = blue[1]
            else:
                gx = (x // 2) % 2
                gy = ((y - ry) // 2) % 2
                in_fold = (x == 24) or (x >= 26)
                if gx == 0 and gy == 0:
                    px[x, y] = coolwhite[3] if in_fold else coolwhite[5]
                elif gx != gy:
                    px[x, y] = blue[3] if in_fold else blue[4]
                else:
                    px[x, y] = blue[1] if in_fold else blue[2]

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-acorn-cradle", (16, 16), draw_acorn_cradle()),
        ("fa-spool-picnic-table", (32, 32), draw_spool_picnic_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()