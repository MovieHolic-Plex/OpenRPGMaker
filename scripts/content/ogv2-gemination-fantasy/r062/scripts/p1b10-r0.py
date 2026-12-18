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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def commit_region(
    img: Image.Image,
    region: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_color: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for (x, y), col in region.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in region:
                is_edge = True
                break
        img.putpixel((x, y), outline_color if is_edge else col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: color {(r, g, b)} not in locked palette at pixel index {idx}")


def draw_boiled_bagel_pole() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    wood = PAL["wood"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flat base
    draw.rectangle([6, 27, 25, 27], fill=pavement[1])
    draw.rectangle([4, 28, 27, 29], fill=pavement[1])
    draw.rectangle([5, 28, 26, 29], fill=pavement[0])
    draw.rectangle([7, 29, 24, 29], fill=asphalt[0])
    draw.rectangle([7, 30, 24, 30], fill=pavement[1])
    draw.rectangle([10, 30, 21, 30], fill=pavement[0])

    # 2. Sturdy flat wooden base in 3/4 view (x=5..26, y=24..28)
    base_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(24, 29):
        x0, x1 = (6, 25) if y in (24, 28) else (5, 26)
        for x in range(x0, x1 + 1):
            if y == 25:
                col = wood[6] if x < 12 else (wood[5] if x < 19 else wood[4])
            elif y == 26:
                col = wood[6] if x < 11 else (wood[5] if x < 18 else (wood[4] if x < 23 else wood[3]))
            elif y == 27:
                col = wood[4] if x < 11 else (wood[3] if x < 18 else (wood[2] if x < 23 else wood[1]))
            else:
                col = wood[4]
            base_reg[(x, y)] = col
    commit_region(img, base_reg, wood[0])
    pset(img, 9, 27, wood[2])
    pset(img, 16, 27, wood[2])
    pset(img, 22, 26, wood[3])

    # 3. Broad shoulder loop arching over top (y=1..11, x=7..24) with open air underneath
    strap_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(1, 12):
        for x in range(7, 25):
            d_out = ((x - 15.5) / 8.6) ** 2 + ((y - 9.5) / 8.6) ** 2
            d_in = ((x - 15.5) / 5.0) ** 2 + ((y - 9.5) / 5.2) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                if x <= 13 and y <= 6:
                    col = red[5] if (x + y) % 3 != 0 else red[4]
                elif x <= 17 and y <= 4:
                    col = red[4]
                elif x <= 11:
                    col = red[4] if x == 8 else red[3]
                elif x <= 20 and y <= 5:
                    col = red[3]
                else:
                    col = red[2] if x == 22 else red[1]
                strap_reg[(x, y)] = col
    commit_region(img, strap_reg, red[0])

    # 4. Open red canvas carrier back rim & deep dark hollow interior (y=7..24, x=6..25)
    back_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(7, 25):
        if y == 7:
            x0, x1 = 10, 21
        elif y == 8:
            x0, x1 = 8, 23
        elif y == 9:
            x0, x1 = 7, 24
        else:
            x0, x1 = 6, 25
        for x in range(x0, x1 + 1):
            if y == 8:
                col = red[4] if x < 16 else red[3]
            elif y == 9 and (x <= 9 or x >= 22):
                col = red[4] if x <= 9 else red[2]
            else:
                # Open hollow interior wall shading
                col = red[1] if (x >= 19 and y <= 15) else red[0]
            back_reg[(x, y)] = col
    commit_region(img, back_reg, red[0])
    # Highlight the curved back rim of the open top mouth
    for x in range(10, 22):
        pset(img, x, 8, red[4] if x < 16 else red[3])
        pset(img, x, 9, red[0])

    # 5. Three fat boiled sesame bagels stacked inside the open/scooped carrier
    def draw_bagel(cy: float, ry: float, is_top: bool, seeds: list[tuple[int, int, int]]) -> None:
        b_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        cx, rx = 15.5, 6.2
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(9, 23):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.38:
                        col = orange[5]
                    elif light > 0.08:
                        col = orange[4]
                    elif light > -0.22:
                        col = orange[3]
                    elif light > -0.50:
                        col = orange[2]
                    else:
                        col = orange[1]
                    b_reg[(x, y)] = col
        commit_region(img, b_reg, orange[0])

        if is_top:
            # 3/4 sunken bagel hole in the top bagel
            pset(img, 14, 12, orange[1])
            pset(img, 15, 12, orange[0])
            pset(img, 16, 12, orange[0])
            pset(img, 17, 12, orange[2])
            pset(img, 15, 11, orange[2])
            pset(img, 16, 11, orange[2])
            # Glossy boiled top highlight arc
            pset(img, 12, 11, orange[5])
            pset(img, 13, 11, orange[5])
            pset(img, 12, 13, orange[5])
            pset(img, 13, 13, orange[5])

        for sx, sy, c_idx in seeds:
            pset(img, sx, sy, cream[c_idx])

    # Bottom bagel (#1)
    draw_bagel(
        cy=21.0,
        ry=2.5,
        is_top=False,
        seeds=[(12, 21, 6), (15, 20, 6), (17, 21, 5), (19, 20, 4)],
    )
    # Middle bagel (#2)
    draw_bagel(
        cy=16.8,
        ry=2.5,
        is_top=False,
        seeds=[(11, 16, 6), (14, 17, 6), (16, 16, 5), (18, 17, 5), (20, 16, 4)],
    )
    # Top bagel (#3) with visible 3/4 top plane & hole
    draw_bagel(
        cy=12.4,
        ry=2.8,
        is_top=True,
        seeds=[(13, 10, 6), (11, 12, 6), (18, 10, 5), (15, 13, 6), (19, 12, 4), (17, 13, 5)],
    )

    # 6. Red canvas carrier front walls with deep U-shaped scooped front (y=10..25, x=6..25)
    front_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(10, 26):
        x0, x1 = (7, 24) if y == 25 else (6, 25)
        for x in range(x0, x1 + 1):
            # U-scoop cutout revealing the 3 stacked bagels
            in_scoop = False
            if y <= 16:
                in_scoop = abs(x - 15.5) < 6.0
            else:
                scoop_d = ((x - 15.5) / 6.0) ** 2 + ((y - 16.0) / 6.7) ** 2
                in_scoop = scoop_d < 1.0
            if in_scoop:
                continue

            # Front & side red canvas shading (top-left light)
            if x <= 9:
                col = red[5] if (x == 7 and y <= 17) else (red[4] if x <= 8 else red[3])
            elif x <= 14:
                col = red[4] if y == 23 else red[3]
            elif x <= 19:
                col = red[3] if y == 23 else red[2]
            elif x <= 22:
                col = red[2]
            else:
                col = red[2] if (x == 23 and y <= 15) else red[1]
            front_reg[(x, y)] = col

    commit_region(img, front_reg, red[0])

    # Rolled canvas hem highlight along the U-scoop rim & strap attachment rivets
    for y in range(11, 22):
        for x in range(8, 24):
            if (x, y) in front_reg and img.getpixel((x, y)) != red[0]:
                # Adjacent to scoop outline on inner side
                if (x + 1, y) in front_reg and img.getpixel((x + 1, y)) == red[0] and x < 15:
                    pset(img, x, y, red[5] if y < 19 else red[4])
                elif (x, y - 1) in front_reg and img.getpixel((x, y - 1)) == red[0] and 12 <= x <= 19:
                    pset(img, x, y, red[4] if x <= 16 else red[3])

    # Canvas stitch accents & brass strap rivets
    for sy in (14, 17, 20, 23):
        pset(img, 7, sy, red[3])
        pset(img, 24, sy, red[1])
    pset(img, 8, 11, yellow[4])
    pset(img, 23, 11, yellow[2])

    return img


def draw_purple_cauliflower() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    cmap = {
        ".": (0, 0, 0, 0),
        # Soft opaque contact shadow
        "s": PAL["pavement"][1],
        "S": PAL["pavement"][0],
        # Purple scalloped cauliflower crown
        "P": PAL["ink"][0],
        "p": PAL["rooftile"][0],
        "1": PAL["rooftile"][1],
        "2": PAL["pink"][1],
        "3": PAL["pink"][2],
        "4": PAL["pink"][3],
        "5": PAL["pink"][4],
        # Two thick folded green leaves
        "G": PAL["foliage"][0],
        "g": PAL["foliage"][1],
        "a": PAL["foliage"][2],
        "b": PAL["foliage"][3],
        "c": PAL["foliage"][4],
        "d": PAL["foliage"][5],
        "e": PAL["foliage"][6],
        # Flat cut stalk base
        "M": PAL["moss"][0],
        "m": PAL["moss"][3],
        "k": PAL["moss"][5],
        "w": PAL["cream"][5],
    }

    rows = [
        "................",
        "....pp.ppp......",
        "..pp45p443ppp...",
        ".p45432454322p..",
        ".p443234321321P.",
        "..p3213432p211P.",
        ".p34321221221P..",
        ".Gp321232111PcG.",
        ".GdGp2211PP1GbG.",
        ".GdecGPPPPGcbaG.",
        ".GcedcGPPGcbagG.",
        "..GbcecGGcbagG..",
        "..GabGwwkmGagG..",
        "..sGGMwwkmMGGs..",
        "...sSSMMMMSSs...",
        ".....sSSSSs.....",
    ]

    for y, row in enumerate(rows):
        if len(row) != 16:
            raise ValueError(f"Row {y} width {len(row)} != 16")
        for x, ch in enumerate(row):
            if ch != ".":
                pset(img, x, y, cmap[ch])

    return img


def draw_felt_bonnet_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    aka = PAL["aka"]
    cream = PAL["cream"]
    tile = PAL["tile"]
    ink = PAL["ink"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under nested bonnets & forward-trailing ribbons
    for y in range(16, 31):
        for x in range(2, 30):
            in_bonnet_sh = ((x - 15.5) / 12.8) ** 2 + ((y - 20.0) / 4.2) ** 2 <= 1.0
            in_rib_l = ((x - 8.0) / 4.2) ** 2 + ((y - 24.0) / 3.2) ** 2 <= 1.0
            in_rib_m = ((x - 13.0) / 4.2) ** 2 + ((y - 26.8) / 3.8) ** 2 <= 1.0
            in_rib_r = ((x - 20.0) / 4.2) ** 2 + ((y - 27.2) / 3.6) ** 2 <= 1.0
            if in_bonnet_sh or in_rib_l or in_rib_m or in_rib_r:
                core = (
                    ((x - 15.5) / 10.5) ** 2 + ((y - 20.0) / 2.8) ** 2 <= 1.0
                    or ((x - 13.0) / 2.8) ** 2 + ((y - 26.8) / 2.5) ** 2 <= 1.0
                    or ((x - 20.0) / 2.8) ** 2 + ((y - 27.2) / 2.4) ** 2 <= 1.0
                )
                inner = ((x - 16.0) / 7.5) ** 2 + ((y - 20.2) / 1.8) ** 2 <= 1.0
                pset(img, x, y, asphalt[0] if inner else (pavement[0] if core else pavement[1]))

    def render_bonnet(
        cx: float,
        cy: float,
        ramp: list[tuple[int, int, int, int]],
        is_front: bool,
    ) -> None:
        max_i = len(ramp) - 1
        crown_cx, crown_cy = cx - 4.0, cy + 0.2
        crown_rx, crown_ry = 5.0, 5.4

        reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        brim_mask: set[tuple[int, int]] = set()
        crown_mask: set[tuple[int, int]] = set()
        notch_creases: list[tuple[int, int]] = []

        for y in range(1, 26):
            for x in range(1, 31):
                # Crown dome (rounded back of side-lying bonnet)
                cnx = (x - crown_cx) / crown_rx
                cny = (y - crown_cy) / crown_ry
                in_crown = (cnx * cnx + cny * cny) <= 1.0

                # Flaring scalloped brim around the face opening
                dx = x - cx
                dy = (y - cy) / 1.04
                r = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)

                in_brim = False
                u = 0.0
                scallop = 0.0
                r_outer = 0.0
                if -2.48 <= theta <= 2.18:
                    u = (theta + 2.48) / (2.18 + 2.48)
                    scallop = abs(math.sin(6.0 * math.pi * u))
                    taper = math.sin(math.pi * u) ** 0.32
                    r_outer = 5.5 + taper * (1.2 + 1.9 * scallop)
                    r_inner = 2.6 if not is_front else 2.9
                    if r_inner <= r <= r_outer:
                        in_brim = True

                if not (in_crown or in_brim):
                    continue

                if in_brim:
                    brim_mask.add((x, y))
                    # 3/4 top-left lighting on flaring scalloped visor
                    light = -0.48 * (dx / 8.0) - 0.78 * (dy / 8.0) + 0.16 * scallop
                    # Right half interior underside of brim curves into the opening
                    if dx > 2.2 and r < r_outer - 1.5:
                        idx = max(1, min(max_i - 2, int(2.3 + light * 2.0)))
                    else:
                        t_shade = (light + 0.72) / 1.48
                        idx = max(1, min(max_i, 1 + int(t_shade * (max_i - 0.2))))
                    # Felt nap texture dither
                    if ((x * 5 + y * 3) % 11 == 0) and idx > 2:
                        idx -= 1
                    reg[(x, y)] = ramp[idx]

                    # Mark V-notch radial creases between scallop lobes
                    if scallop < 0.22 and r > r_outer - 2.3 and 0.10 < u < 0.90:
                        notch_creases.append((x, y))
                else:
                    crown_mask.add((x, y))
                    light = -0.58 * cnx - 0.74 * cny
                    t_shade = (light + 0.78) / 1.55
                    idx = max(1, min(max_i - 1, 1 + int(t_shade * (max_i - 1.1))))
                    if ((x * 3 + y * 7) % 9 == 0) and idx > 1:
                        idx -= 1
                    reg[(x, y)] = ramp[idx]

        commit_region(img, reg, ramp[0])

        # Seam crease between rounded crown and flaring scalloped brim
        for x, y in crown_mask:
            if img.getpixel((x, y)) == ramp[0]:
                continue
            if any((nx, ny) in brim_mask for nx, ny in ((x + 1, y), (x, y - 1), (x, y + 1))):
                pset(img, x, y, ramp[1] if y >= cy - 1 else ramp[2])

        # Crisp V-notch scallop creases along the brim
        for x, y in notch_creases:
            if img.getpixel((x, y)) != ramp[0]:
                pset(img, x, y, ramp[1] if y > cy else ramp[2])

        if not is_front:
            # Dark nested opening shadow where the next bonnet tucks inside
            for y in range(int(cy - 4), int(cy + 5)):
                for x in range(int(cx - 2), int(cx + 5)):
                    if ((x - (cx + 0.8)) / 3.4) ** 2 + ((y - (cy + 0.2)) / 3.9) ** 2 <= 1.0:
                        if (x, y) in reg:
                            pset(img, x, y, ramp[0] if x < cx + 1.5 else ramp[1])

    def render_ribbon_tail(
        pts: list[tuple[float, float]],
        hw_start: float,
        hw_end: float,
        ramp: list[tuple[int, int, int, int]],
        phase: float,
    ) -> None:
        rib_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        samples = 64
        curve: list[tuple[float, float, float]] = []
        for i in range(samples + 1):
            t = i / samples
            # Quadratic Bezier interpolation through 3 control points
            x = (1 - t) ** 2 * pts[0][0] + 2 * (1 - t) * t * pts[1][0] + t ** 2 * pts[2][0]
            y = (1 - t) ** 2 * pts[0][1] + 2 * (1 - t) * t * pts[1][1] + t ** 2 * pts[2][1]
            curve.append((x, y, t))

        max_i = len(ramp) - 1
        for py in range(16, 31):
            for px in range(2, 28):
                best_d = 999.0
                best_t = 0.0
                best_side = 0.0
                for cx_p, cy_p, t in curve:
                    d = math.hypot(px - cx_p, (py - cy_p) * 1.05)
                    if d < best_d:
                        best_d = d
                        best_t = t
                        best_side = px - cx_p
                hw = hw_start + (hw_end - hw_start) * best_t
                if best_d <= hw:
                    # Swallowtail V-notch cutout at the trailing forward ribbon tip
                    if best_t > 0.78 and abs(best_side) < (best_t - 0.78) * 9.5:
                        continue
                    ripple = math.sin(best_t * 7.2 + phase)
                    light = 0.52 + 0.35 * ripple - 0.16 * (best_side / max(1.0, hw))
                    idx = max(1, min(max_i, 1 + int(light * (max_i - 0.3))))
                    rib_reg[(px, py)] = ramp[idx]

        commit_region(img, rib_reg, ramp[0])

    # Back-left ribbon tail trailing forward from the nested outer bonnets
    render_ribbon_tail(
        pts=[(10.5, 17.5), (7.5, 21.5), (5.5, 25.8)],
        hw_start=1.8,
        hw_end=2.3,
        ramp=pink,
        phase=0.4,
    )

    # 2. Three nested felt bonnets lying on their sides (back-left to front-right)
    render_bonnet(cx=11.0, cy=10.4, ramp=aka, is_front=False)
    render_bonnet(cx=15.6, cy=12.4, ramp=cream, is_front=False)
    render_bonnet(cx=20.2, cy=14.5, ramp=tile, is_front=True)

    # 3. One deep dark opening framed by the frontmost flaring scalloped brim
    open_cx, open_cy = 20.8, 14.7
    open_rx, open_ry = 3.3, 3.9
    for y in range(10, 20):
        for x in range(17, 26):
            nx = (x - open_cx) / open_rx
            ny = (y - open_cy) / open_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.72 and (nx > 0.2 or ny > 0.3):
                    col = tile[0]
                elif nx > 0.35:
                    col = ink[1]
                else:
                    col = ink[0]
                pset(img, x, y, col)
            elif 1.0 < d2 <= 1.38 and x <= 20:
                # Crisp inner crown lip framing the left edge of the dark opening
                pset(img, x, y, tile[0] if d2 < 1.20 else tile[4])

    # Subtle ribbon band wrapping the frontmost bonnet's crown-to-brim neck
    for by, bx in ((10, 16), (11, 16), (12, 15), (13, 15), (14, 15), (15, 15), (16, 16), (17, 16), (18, 17)):
        pset(img, bx, by, yellow[4] if by < 14 else yellow[3])
        pset(img, bx - 1, by, yellow[2] if by < 15 else yellow[1])

    # 4. Broad silk ribbon tails trailing forward from the chin tie corner
    render_ribbon_tail(
        pts=[(19.8, 20.2), (20.2, 24.8), (20.0, 29.5)],
        hw_start=2.0,
        hw_end=2.6,
        ramp=yellow,
        phase=1.8,
    )
    render_ribbon_tail(
        pts=[(16.8, 19.5), (13.8, 24.2), (11.2, 29.0)],
        hw_start=2.0,
        hw_end=2.6,
        ramp=yellow,
        phase=0.3,
    )

    # Gathered tie knot where the two broad foreground ribbon tails meet the bonnet brim
    knot_reg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(18, 22):
        for x in range(15, 20):
            if ((x - 17.3) / 2.2) ** 2 + ((y - 19.6) / 1.7) ** 2 <= 1.0:
                col = yellow[5] if (x <= 17 and y <= 19) else (yellow[4] if y <= 19 else yellow[2])
                knot_reg[(x, y)] = col
    commit_region(img, knot_reg, yellow[0])

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-boiled-bagel-pole", (32, 32), draw_boiled_bagel_pole()),
        ("fa-market-purple-cauliflower", (16, 16), draw_purple_cauliflower()),
        ("fa-market-felt-bonnet-stack", (32, 32), draw_felt_bonnet_stack()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()