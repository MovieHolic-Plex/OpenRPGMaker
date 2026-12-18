import math
import os
import pathlib
import random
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_pretzel_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = RAMP["straw"]
    soil = RAMP["soil"]
    wood = RAMP["wood"]
    floorwood = RAMP["floorwood"]
    cedar = RAMP["cedar"]
    orange = RAMP["orange"]
    cream = RAMP["cream"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for x in range(7, 25):
        put_px(img, x, 29, soil[0] if x < 16 else wood[0])
    for x in range(9, 23):
        put_px(img, x, 30, wood[0])

    # 2. Round/oval basket back rim & dark interior bowl (3/4 top-down ellipse)
    cx, cy = 15.5, 18.0
    rx_out, ry_out = 12.5, 5.1
    rx_in, ry_in = 10.6, 3.7

    for y in range(13, 24):
        for x in range(3, 29):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            dist_o = dx_o * dx_o + dy_o * dy_o
            if dist_o <= 1.0:
                dx_i = (x - cx) / rx_in
                dy_i = (y - (cy + 0.3)) / ry_in
                dist_i = dx_i * dx_i + dy_i * dy_i
                if dist_i <= 1.0:
                    # Deep interior basket shade
                    put_px(img, x, y, soil[1] if x < 16 else straw[0])
                elif y <= 19:
                    # Back braided wicker rim
                    if dist_o >= 0.80 or y == 13:
                        put_px(img, x, y, straw[0] if x < 18 else soil[0])
                    else:
                        twist = (x + y) % 3
                        if x < 13:
                            col = straw[4] if twist != 0 else straw[3]
                        elif x < 20:
                            col = straw[3] if twist != 0 else straw[2]
                        else:
                            col = straw[2] if twist != 0 else straw[1]
                        put_px(img, x, y, col)

    # 3. Seven small round golden bread rolls clustered organically inside
    rolls = [
        (13.2, 15.7, 2.8, 2.2),
        (18.4, 15.8, 2.8, 2.2),
        (8.4, 16.7, 2.7, 2.1),
        (22.8, 17.0, 2.7, 2.1),
        (15.7, 18.4, 3.0, 2.3),
        (10.3, 19.2, 2.9, 2.2),
        (20.9, 19.3, 2.8, 2.2),
    ]

    for rcx, rcy, rrx, rry in rolls:
        x0, x1 = int(math.floor(rcx - rrx - 1)), int(math.ceil(rcx + rrx + 1))
        y0, y1 = int(math.floor(rcy - rry - 1)), int(math.ceil(rcy + rry + 1))
        inside = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - rcx) / rrx
                ny = (y - rcy) / rry
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))

        for (x, y) in inside:
            is_edge = any(
                (x + ox, y + oy) not in inside
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            nx = (x - rcx) / rrx
            ny = (y - rcy) / rry
            if is_edge:
                if nx + ny > 0.45:
                    col = orange[0]
                else:
                    col = orange[1]
            else:
                light = -0.55 * nx - 0.75 * ny
                if light > 0.42:
                    col = orange[5]
                elif light > 0.08:
                    col = orange[4]
                elif light > -0.28:
                    col = orange[3]
                else:
                    col = orange[2]
            put_px(img, x, y, col)

        # Tiny baked score highlight slash on top of each small roll
        sx = int(round(rcx - 0.5))
        sy = int(round(rcy - 0.6))
        if (sx, sy) in inside:
            put_px(img, sx, sy, cream[5])
        if (sx + 1, sy) in inside:
            put_px(img, sx + 1, sy, orange[5])

    # 4. Front braided rim and woven 3/4 front basket wall overlapping roll bases
    for x in range(3, 29):
        dx = (x - cx) / rx_out
        if abs(dx) > 1.0:
            continue
        y_rim_f = 18.0 + 4.5 * math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim_top = int(round(y_rim_f)) - 1
        y_rim_bot = y_rim_top + 1

        # Bottom curve of basket wall
        dx_b = (x - cx) / 10.6
        if abs(dx_b) <= 1.0:
            y_bot = int(round(27.0 + 2.2 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))))
        else:
            y_bot = int(round(18.0 + 6.5 * (1.0 - (abs(dx) - 0.8) / 0.2)))

        for y in range(y_rim_top, y_bot + 1):
            t = max(0.0, min(1.0, (y - 18.0) / 11.0))
            half_w = 12.5 - 2.3 * (t ** 1.2)
            if abs(x - cx) > half_w + 0.35:
                continue

            is_side_edge = abs(x - cx) >= half_w - 0.65
            is_bot_edge = (y == y_bot)
            nx = (x - cx) / max(1.0, half_w)

            if y == y_rim_top:
                if is_side_edge:
                    col = straw[0] if nx < 0.2 else soil[0]
                else:
                    twist = (x + y) % 3
                    if nx < -0.25:
                        col = straw[5] if twist == 0 else straw[4]
                    elif nx < 0.35:
                        col = straw[4] if twist != 1 else straw[3]
                    else:
                        col = straw[3] if twist == 0 else straw[2]
                put_px(img, x, y, col)
            elif y == y_rim_bot:
                if is_side_edge or is_bot_edge:
                    col = straw[0] if nx < 0.2 else soil[0]
                else:
                    twist = (x + y) % 3
                    if nx < -0.25:
                        col = straw[4] if twist != 2 else straw[3]
                    elif nx < 0.35:
                        col = straw[3] if twist != 2 else straw[2]
                    else:
                        col = straw[2] if twist != 2 else straw[1]
                put_px(img, x, y, col)
            elif is_side_edge or is_bot_edge:
                put_px(img, x, y, straw[0] if nx < -0.1 else soil[0])
            elif y == y_rim_bot + 1:
                # Subtle crease shadow directly beneath rolled rim
                put_px(img, x, y, straw[2] if nx < -0.3 else (straw[1] if nx < 0.3 else straw[0]))
            else:
                # Checkered horizontal/vertical woven wicker wall
                wy = y - 21
                cell = (x + (wy % 2) * 2) % 4
                if nx < -0.28:
                    if cell == 0:
                        col = straw[5]
                    elif cell in (1, 3):
                        col = straw[4]
                    else:
                        col = straw[2]
                elif nx <= 0.30:
                    if cell == 0:
                        col = straw[4]
                    elif cell in (1, 3):
                        col = straw[3]
                    else:
                        col = straw[1]
                else:
                    if cell == 0:
                        col = straw[2]
                    elif cell in (1, 3):
                        col = straw[1]
                    else:
                        col = straw[0]
                put_px(img, x, y, col)

    # 5. Pretzel-shaped arching wicker handle over the basket + rim binding ears
    handle_colors = {
        "O": floorwood[0],
        "D": floorwood[1],
        "M": floorwood[2],
        "B": floorwood[3],
        "L": floorwood[4],
        "H": floorwood[5],
        "S": cedar[6],
    }
    pretzel_handle_map = [
        "................................",  # y=00
        ".........OOOO......OOOO.........",  # y=01
        ".......OOHSLBOO..OOBHLBOO.......",  # y=02
        "......OHLOOOBLBOOBMDOOOBMO......",  # y=03
        ".....OHLO....OHLOMO....OBMO.....",  # y=04
        ".....OLBO....ODHLBO....OBDO.....",  # y=05
        "....OHLBO...OBMOOHLO...OMBDO....",  # y=06
        "....OLBOLOOBMO....OBMOOMOBDO....",  # y=07
        "...OHBOOBLBMBO....OBMBMDOOBDO...",  # y=08
        "...OLBO.OOLHBLBMBMDBMDOO.OMDO...",  # y=09
        "..OHBO....OOOOOOOOOOOO....OBDO..",  # y=10
        "..OLBO....................OMDO..",  # y=11
        "..OHMO....................OBDO..",  # y=12
        "..OLBO....................OMDO..",  # y=13
        "..OHMO....................OBDO..",  # y=14
        "..OLBO....................OMDO..",  # y=15
        "..OHLBO..................OBMDO..",  # y=16
        "..OLHBO..................OMDBO..",  # y=17
        "..OBMBO..................ODMDO..",  # y=18
        "...OOO....................OOO...",  # y=19
    ]

    for y, row in enumerate(pretzel_handle_map):
        if len(row) != 32:
            raise ValueError(f"Invalid handle row width at y={y}")
        for x, ch in enumerate(row):
            if ch != ".":
                col = handle_colors[ch]
                if ch == "O" and x > 20 and y >= 7:
                    col = wood[0]
                put_px(img, x, y, col)

    return img


def draw_red_cabbage_halves():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cmap = {
        "k": RAMP["ink"][0],
        "w": RAMP["wood"][0],
        "u": RAMP["wood"][1],
        "d": RAMP["wood"][2],
        "b": RAMP["cedar"][1],
        "c": RAMP["cedar"][2],
        "g": RAMP["cedar"][3],
        "t": RAMP["cedar"][4],
        "y": RAMP["cedar"][5],
        "z": RAMP["cedar"][6],
        "P": RAMP["brick"][0],
        "D": RAMP["rooftile"][1],
        "M": RAMP["pink"][1],
        "R": RAMP["pink"][2],
        "L": RAMP["pink"][3],
        "H": RAMP["pink"][4],
        "F": RAMP["pink"][5],
        "C": RAMP["cream"][5],
        "W": RAMP["white"][6],
    }

    # Left half: rounded outer purple cabbage dome cut-side-down (no white swirl).
    # Right half: leaning against the left half on a 3/4 wooden cutting board,
    # revealing the purple-and-white branching cabbage core & curls on ONE face only.
    cabbage_rows = [
        "................................",  # y=00
        ".......PPPPPP...................",  # y=01
        ".....PPLHHLLRPP.................",  # y=02
        "....PLHHHLLRMRPPPPPP............",  # y=03
        "....PHHLLDPPRMDPLMMRPP..........",  # y=04
        "...PPHLLRMLHRRkMDFCCFMMP........",  # y=05
        "...PLLLRRRLRMDkMCWDDCCMRP.......",  # y=06
        "..uPLFRRMDMRMDkMFDWCDCMMRuuu....",  # y=07
        ".uzPLHRMRDDRMDkMDMCWWCDMRtyuuu..",  # y=08
        ".uzPMRRRDDMDMDkPRDFCWWCMMRtywyu.",  # y=09
        ".uygPRRMMDDMDdkkMRRMMDDMMRtgttu.",  # y=10
        ".uytyPPDDDDdddkdkMRRDDDDMktybbu.",  # y=11
        ".utytytdddddddddkkddddddddbuwww.",  # y=12
        ".ucccccccccccccbbbbbbbbbbbcu....",  # y=13
        ".uuuuuuuuuuuuuuwwwwwwwwwwwwu....",  # y=14
        "..wwwwwwwwwwwwwwkkkkkkkkkkk.....",  # y=15
    ]

    if len(cabbage_rows) != 16:
        raise ValueError("Invalid cabbage row count")

    for y, row in enumerate(cabbage_rows):
        if len(row) != 32:
            raise ValueError(f"Invalid cabbage row width at y={y}: {len(row)}")
        for x, ch in enumerate(row):
            if ch != ".":
                put_px(img, x, y, cmap[ch])

    return img


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} not in palette at index {idx}"
            )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pretzel-basket", (32, 32), draw_pretzel_basket()),
        ("fa-market-red-cabbage-halves", (32, 16), draw_red_cabbage_halves()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()