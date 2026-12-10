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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        pset(img, x, y, color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                img.putpixel((x, y), color)


def blit_ascii(
    img: Image.Image,
    grid: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    ox: int = 0,
    oy: int = 0,
) -> None:
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                pset(img, ox + dx, oy + dy, cmap[ch])


def draw_pineapple_cooler() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yel = RAMP["yellow"]
    org = RAMP["orange"]
    fol = RAMP["foliage"]
    pav = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the flared foot
    fill_ellipse(img, 15.0, 28.4, 8.6, 2.2, pav[1])
    fill_ellipse(img, 15.0, 28.1, 6.6, 1.5, pav[0])

    # 2. Flared gold foot (pedestal with 3/4 top flare)
    foot_spans = {
        24: (12, 18),
        25: (11, 19),
        26: (9, 21),
        27: (9, 21),
        28: (10, 20),
        29: (12, 18),
    }
    foot_mask = set()
    for y, (x1, x2) in foot_spans.items():
        for x in range(x1, x2 + 1):
            foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, yel[0])
        else:
            if y <= 25:
                # Neck tucked under belly overhang
                c = yel[2] if x <= 14 else (yel[1] if x <= 16 else org[1])
            elif y == 26:
                # 3/4 flared upper slope catching top-left light
                if x <= 12:
                    c = yel[5]
                elif x <= 15:
                    c = yel[4]
                elif x <= 18:
                    c = yel[3]
                else:
                    c = yel[2]
            else:
                # Lower foot rim
                if x <= 13:
                    c = yel[4]
                elif x <= 16:
                    c = yel[3]
                elif x <= 18:
                    c = yel[2]
                else:
                    c = yel[1]
            pset(img, x, y, c)

    # 3. Small ornate side lug handles
    for y in range(15, 19):
        pset(img, 4, y, yel[0])
        pset(img, 5, y, yel[0] if y in (15, 18) else (yel[4] if y == 16 else yel[3]))
        pset(img, 26, y, yel[0])
        pset(img, 25, y, yel[0] if y in (15, 18) else (yel[2] if y == 16 else yel[1]))
    pset(img, 3, 16, yel[0])
    pset(img, 3, 17, yel[0])
    pset(img, 4, 16, yel[4])
    pset(img, 4, 17, yel[3])
    pset(img, 27, 16, yel[0])
    pset(img, 27, 17, yel[0])
    pset(img, 26, 16, yel[2])
    pset(img, 26, 17, yel[1])

    # 4. Plump pineapple belly with broad 6x6 diamond facets
    belly_spans = {
        11: (9, 21),
        12: (8, 22),
        13: (7, 23),
        14: (6, 24),
        15: (6, 24),
        16: (5, 25),
        17: (5, 25),
        18: (5, 25),
        19: (5, 25),
        20: (6, 24),
        21: (6, 24),
        22: (7, 23),
        23: (9, 21),
        24: (11, 19),
    }
    belly_mask = set()
    for y, (x1, x2) in belly_spans.items():
        for x in range(x1, x2 + 1):
            belly_mask.add((x, y))

    diamond_centers = [
        (9, 12), (15, 12), (21, 12),
        (6, 15), (12, 15), (18, 15), (24, 15),
        (9, 18), (15, 18), (21, 18),
        (6, 21), (12, 21), (18, 21), (24, 21),
        (9, 24), (15, 24), (21, 24),
    ]

    for (x, y) in belly_mask:
        is_edge = any((x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, yel[0])
            continue

        # Global spherical illumination from top-left
        nx = (x - 15.0) / 10.0
        ny = (y - 17.5) / 7.5
        light = -0.68 * nx - 0.52 * ny
        if light > 0.35:
            base_idx = 4
        elif light > 0.02:
            base_idx = 3
        elif light > -0.35:
            base_idx = 2
        else:
            base_idx = 1

        # Broad diamond groove lattice: (x+y)%6 == 0 or (x-y)%6 == 0
        is_groove = ((x + y) % 6 == 0) or ((x - y) % 6 == 0)
        if is_groove:
            if base_idx >= 3:
                c = org[2] if x >= 15 else yel[1]
            elif base_idx == 2:
                c = yel[1]
            else:
                c = yel[0]
            pset(img, x, y, c)
            continue

        # Nearest diamond facet center for chiseled beveling & central tuft pip
        best_c = min(diamond_centers, key=lambda pt: abs(x - pt[0]) + abs(y - pt[1]))
        dx = x - best_c[0]
        dy = y - best_c[1]

        if dx == 0 and dy == 0:
            # Central pineapple bract pip
            idx = min(5, base_idx + 1)
            c = yel[idx]
        elif dx == 0 and dy == 1:
            # Underside shadow of central pip
            c = org[2] if base_idx >= 3 else yel[1]
        elif dx <= 0 and dy <= 0:
            # Upper-left chiseled diamond facet face
            idx = min(5, base_idx + 1)
            c = yel[idx]
        elif dx >= 0 and dy >= 0:
            # Lower-right diamond facet face
            if base_idx == 3:
                c = org[3]
            else:
                c = yel[max(1, base_idx - 1)]
        else:
            c = yel[base_idx]

        pset(img, x, y, c)

    # 5. Fitted golden lid (clear 3/4 top plane + overhanging collar rim)
    lid_rim = set()
    lid_top = set()
    for y in range(6, 15):
        for x in range(6, 25):
            rx_n = (x - 15.0) / 8.3
            ry_n = (y - 10.6) / 3.4
            if rx_n * rx_n + ry_n * ry_n <= 1.0:
                lid_rim.add((x, y))
            tx_n = (x - 15.0) / 7.2
            ty_n = (y - 9.6) / 2.6
            if tx_n * tx_n + ty_n * ty_n <= 1.0:
                lid_top.add((x, y))

    # Cast shadow from lid overhang onto upper belly
    for (x, y) in lid_rim:
        if (x, y + 1) in belly_mask and (x, y + 1) not in lid_rim:
            if 7 <= x <= 23:
                pset(img, x, y + 1, yel[1] if x <= 17 else yel[0])

    for (x, y) in lid_rim:
        is_rim_edge = any((x + dx, y + dy) not in lid_rim for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim_edge:
            pset(img, x, y, yel[0])
        elif (x, y) in lid_top:
            # 3/4 visible top surface of fitted lid
            nx = (x - 15.0) / 7.2
            ny = (y - 9.6) / 2.6
            if nx + ny < -0.35:
                c = yel[5]
            elif nx + ny < 0.25:
                c = yel[4]
            elif nx + ny < 0.75:
                c = yel[3]
            else:
                c = yel[2]
            # Contact shadow right around leaf crown socket
            if 11 <= x <= 19 and 8 <= y <= 10:
                c = yel[2] if x <= 15 else yel[1]
            pset(img, x, y, c)
        else:
            # Vertical fitted collar lip of lid
            if x <= 11:
                c = yel[4]
            elif x <= 15:
                c = yel[5]
            elif x <= 19:
                c = yel[3]
            else:
                c = yel[2]
            pset(img, x, y, c)

    # Bright front rim highlight between top plane and front collar lip
    for x in range(10, 18):
        pset(img, x, 12, yel[5] if x <= 14 else yel[4])

    # 6. Stiff green leaf crown above fitted lid
    leaf_crown_map = [
        "...............f................",
        "..........f...f6f...f...........",
        ".........f6f..f5f..f4f..........",
        ".........f54ff543ff43f..........",
        ".....ff...f54ff43f32f...ff......",
        "....f65ff.f434433322f.ff43f.....",
        ".....f544ff332443222ff432f......",
        "......ff443221232112332ff.......",
        ".......ff5543211124432ff........",
        ".......f654f.f543f.f432f........",
        ".......fff...f543f...fff........",
        "..............fff...............",
    ]
    assert len(leaf_crown_map) == 12 and all(len(r) == 32 for r in leaf_crown_map)
    leaf_cmap = {
        "f": fol[0],
        "1": fol[1],
        "2": fol[2],
        "3": fol[3],
        "4": fol[4],
        "5": fol[5],
        "6": fol[6],
    }
    blit_ascii(img, leaf_crown_map, leaf_cmap, 0, 0)

    return img


def draw_unicorn_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    stn = RAMP["stone"]
    mid = RAMP["midori"]
    tel = RAMP["teal"]
    cha = RAMP["cha"]
    yel = RAMP["yellow"]
    pav = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the stepped stone plinth
    hline(img, 4, 28, 46, pav[1])
    hline(img, 3, 29, 45, pav[1])
    hline(img, 5, 27, 45, pav[0])
    vline(img, 29, 41, 44, pav[1])

    # 2. Stepped Stone Plinth (Strict 3/4 Top-Down Rectangular Tiers)
    # Tier 1 (lower wider step): x=3..28, top plane y=33..40, front face y=41..44
    hline(img, 4, 27, 33, stn[0])
    for y in range(34, 45):
        pset(img, 3, y, stn[0])
        pset(img, 28, y, stn[0])
    hline(img, 3, 28, 44, stn[0])

    # Tier 1 top plane surface (y=34..39) + front bevel (y=40)
    for y in range(34, 40):
        for x in range(4, 28):
            if x <= 10 and y <= 36:
                c = stn[6]
            elif x <= 21:
                c = stn[5]
            else:
                c = stn[4]
            # Right-side shadow cast by Tier 2 onto Tier 1 top wing
            if x in (26, 27) and 34 <= y <= 38:
                c = stn[3]
            pset(img, x, y, c)
    for x in range(4, 28):
        pset(img, x, 40, stn[6] if x <= 19 else stn[5])

    # Tier 1 front vertical riser (y=41..43) with carved ashlar block joints
    for y in range(41, 44):
        for x in range(4, 28):
            if x in (10, 20):
                c = stn[1]
            elif x in (11, 21) and y == 41:
                c = stn[4]
            elif x <= 18:
                c = stn[3] if y < 43 else stn[2]
            else:
                c = stn[2] if y < 43 else stn[1]
            pset(img, x, y, c)

    # Tier 2 (upper plinth block): x=5..26, top plane y=26..33, front face y=34..37
    hline(img, 6, 25, 26, stn[0])
    for y in range(27, 38):
        pset(img, 5, y, stn[0])
        pset(img, 26, y, stn[0])
    hline(img, 5, 26, 37, stn[0])

    # Tier 2 broad 3/4 top plane (y=27..32) + front bevel (y=33)
    for y in range(27, 33):
        for x in range(6, 26):
            if x <= 14 and y <= 29:
                c = stn[6]
            elif x <= 20:
                c = stn[5]
            else:
                c = stn[4]
            pset(img, x, y, c)
    for x in range(6, 26):
        pset(img, x, 33, stn[6] if x <= 18 else stn[5])

    # Tier 2 front vertical face (y=34..36) with sunken carved relief panel
    for y in range(34, 37):
        for x in range(6, 26):
            if 9 <= x <= 22 and y == 35:
                c = stn[1] if x <= 15 else stn[2]
            elif 9 <= x <= 22 and y == 36:
                c = stn[4] if x <= 17 else stn[3]
            else:
                c = stn[3] if x <= 18 else stn[2]
            pset(img, x, y, c)

    # Soft body under-shadow on plinth top surface beneath unicorn barrel
    hline(img, 14, 21, 29, stn[3])
    hline(img, 13, 22, 30, stn[3])

    # 3. Patinated Bronze Unicorn in Profile with Raised Foreleg & Gilded Horn
    unicorn_map = [
        "..gg............................",
        ".g43g...........................",
        "..g42g..........................",
        "...g34g.........................",
        "....g32g...oo...................",
        ".....g43g.oohoo.................",
        "......g32gohlpo.................",
        ".......g21hlplvo................",
        ".......ohlpobpblo...............",
        "......ohlpwpppbmlo..............",
        ".....ohlpwbpppbpvmo.............",
        "....ohlpbmmooppbpmo.............",
        "....obmboo..opppbvmo............",
        "......oo...ohllppbmmo...ooo.....",
        "..........ohllllpvlloo.ohlpo....",
        ".........ohllppvllllhlohllpmo...",
        ".........olpwppppplllwbobppmo...",
        "........ohlcwppbpbpppwbo.oppmo..",
        "......oohllpbbbbbbbbppbo..opbmo.",
        ".....ohlcwpmodddmmbbppbo..opbmo.",
        ".....obmpmoo.opmo.odmpbo..opmmo.",
        "......obpbo..opmo.odmbpbo.odmmo.",
        ".......obpbo.opmo.odmobpo.odmo..",
        ".......obcmo.opmo.odmobpo.odmo..",
        "........ooo..opmo.odmobpo.odmo..",
        ".............opmo.odmobpo.odoo..",
        ".............opmo.odmobpo..oo...",
        ".............opmo.odmobpo.......",
        "............sopmosodmobpo.......",
        "...........SohpmoSodmobpos......",
        "...........SoooooSoooowpos......",
        "............sssss.sSohpmos......",
        "...................Sooooos......",
    ]
    assert len(unicorn_map) == 33 and all(len(r) == 32 for r in unicorn_map)
    unicorn_cmap = {
        "g": yel[0],
        "1": yel[2],
        "2": yel[3],
        "3": yel[4],
        "4": yel[5],
        "o": mid[0],
        "d": mid[1],
        "m": mid[2],
        "b": mid[3],
        "p": mid[4],
        "l": mid[5],
        "h": mid[6],
        "v": tel[3],
        "w": cha[4],
        "c": cha[5],
        "s": stn[3],
        "S": stn[2],
    }
    blit_ascii(img, unicorn_map, unicorn_cmap, 0, 0)

    return img


def draw_rosette_board() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    dw = RAMP["darkwood"]
    wd = RAMP["wood"]
    mp = RAMP["maple"]
    rd = RAMP["red"]
    yl = RAMP["yellow"]
    pav = RAMP["pavement"]

    # 1. Soft opaque contact shadows under the 3 easel feet & hanging ribbon tails
    fill_ellipse(img, 15.5, 40.0, 3.0, 1.3, pav[1])
    fill_ellipse(img, 15.5, 40.0, 1.8, 0.8, pav[0])
    fill_ellipse(img, 6.0, 45.2, 3.4, 1.3, pav[1])
    fill_ellipse(img, 6.0, 45.0, 2.2, 0.9, pav[0])
    fill_ellipse(img, 25.0, 45.2, 3.4, 1.3, pav[1])
    fill_ellipse(img, 25.0, 45.0, 2.2, 0.9, pav[0])
    hline(img, 9, 22, 44, pav[1])

    # 2. Rear easel third leg (receding in 3/4 space) & top easel mast clamp
    for y in range(34, 41):
        pset(img, 14, y, dw[0])
        pset(img, 15, y, dw[2] if y < 40 else dw[0])
        pset(img, 16, y, dw[1] if y < 40 else dw[0])
        pset(img, 17, y, dw[0])

    # Top A-frame mast finial above board (y=1..5) showing 3/4 top cap
    hline(img, 14, 17, 1, dw[0])
    for y in (2, 3):
        pset(img, 13, y, dw[0])
        pset(img, 14, y, wd[5] if y == 2 else dw[5])
        pset(img, 15, y, wd[4] if y == 2 else dw[5])
        pset(img, 16, y, dw[5] if y == 2 else dw[4])
        pset(img, 17, y, dw[4])
        pset(img, 18, y, dw[0])
    for y in (4, 5):
        pset(img, 13, y, dw[0])
        pset(img, 14, y, dw[4])
        pset(img, 15, y, yl[4] if y == 4 else dw[3])
        pset(img, 16, y, yl[2] if y == 4 else dw[2])
        pset(img, 17, y, dw[2])
        pset(img, 18, y, dw[0])

    # 3. Front easel legs & horizontal lower cross-brace (y=34..45)
    # Cross-brace at y=37..39
    hline(img, 7, 24, 37, dw[0])
    hline(img, 7, 24, 38, dw[4])
    hline(img, 7, 24, 39, dw[0])

    # Left front leg angling slightly outward from x=6..9 (y=35) to x=4..7 (y=45)
    for y in range(35, 46):
        shift = (y - 35) // 5
        x0 = 6 - shift
        pset(img, x0, y, dw[0])
        if y == 45:
            pset(img, x0 + 1, y, dw[0])
            pset(img, x0 + 2, y, dw[0])
        else:
            pset(img, x0 + 1, y, wd[4] if y < 40 else dw[5])
            pset(img, x0 + 2, y, dw[3] if y < 42 else dw[2])
        pset(img, x0 + 3, y, dw[0])

    # Right front leg angling slightly outward from x=22..25 (y=35) to x=24..27 (y=45)
    for y in range(35, 46):
        shift = (y - 35) // 5
        x0 = 22 + shift
        pset(img, x0, y, dw[0])
        if y == 45:
            pset(img, x0 + 1, y, dw[0])
            pset(img, x0 + 2, y, dw[0])
        else:
            pset(img, x0 + 1, y, dw[3])
            pset(img, x0 + 2, y, dw[1])
        pset(img, x0 + 3, y, dw[0])

    # 4. Dark Oak Display Board (3/4 top plank y=5..9 + framed face y=10..30 + shelf tray y=30..34)
    # Thick 3/4 top plane of tilted oak board (trapezoidal depth y=5..9)
    top_spans = {
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
    }
    for y, (x1, x2) in top_spans.items():
        if y == 5:
            hline(img, x1, x2, y, dw[0])
        else:
            pset(img, x1, y, dw[0])
            pset(img, x2, y, dw[0])
            for x in range(x1 + 1, x2):
                if y == 9:
                    # Crisp front bevel highlight of board top plane
                    c = wd[5] if x <= 18 else wd[4]
                elif y == 6:
                    c = wd[4] if x <= 17 else dw[5]
                else:
                    # Subtle oak woodgrain across top plane
                    c = dw[5] if (x + y) % 5 != 0 else wd[4]
                    if x >= 21:
                        c = dw[4]
                pset(img, x, y, c)

    # Re-stamp mast clamp grip front edge overlapping top back of board
    hline(img, 14, 17, 5, dw[0])
    pset(img, 14, 6, dw[3])
    pset(img, 15, 6, dw[3])
    pset(img, 16, 6, dw[2])
    pset(img, 17, 6, dw[0])

    # Front framed oak board face (y=10..30, x=4..27)
    for y in range(10, 31):
        pset(img, 4, y, dw[0])
        pset(img, 5, y, dw[4] if y < 26 else dw[3])
        pset(img, 6, y, dw[1])
        for x in range(7, 25):
            if y == 10:
                c = dw[1]
            else:
                # Subtle dark oak horizontal grain
                grain = (y * 3 + x // 4) % 7
                if grain == 0:
                    c = dw[3] if x < 18 else dw[2]
                elif grain == 3:
                    c = dw[1]
                else:
                    c = dw[2]
            pset(img, x, y, c)
        pset(img, 25, y, dw[3])
        pset(img, 26, y, dw[2])
        pset(img, 27, y, dw[0])

    # Projecting 3/4 oak easel shelf/ledge (top shelf plane y=30..32, front lip y=33..34, x=3..28)
    hline(img, 4, 27, 30, dw[1])
    for y in (31, 32):
        pset(img, 3, y, dw[0])
        pset(img, 28, y, dw[0])
        for x in range(4, 28):
            if y == 32:
                c = wd[5] if x <= 18 else wd[4]
            else:
                c = dw[5] if x <= 20 else dw[4]
            pset(img, x, y, c)
    for y in (33, 34):
        pset(img, 3, y, dw[0])
        pset(img, 28, y, dw[0])
        for x in range(4, 28):
            if y == 34:
                c = dw[0]
            else:
                c = dw[3] if x <= 19 else dw[2]
            pset(img, x, y, c)

    # 5. Two Broad Forked Crimson Tails Extending Below the Board (y=25..43)
    # Left tail: x=8..14, Right tail: x=17..23 (stepping forward over shelf at y=31..32)
    def draw_forked_tail(x_left: int, is_left_tail: bool) -> None:
        x_right = x_left + 6
        x_mid = x_left + 3
        for y in range(25, 44):
            for x in range(x_left, x_right + 1):
                # Swallowtail V-notch cutout at bottom (y=40..43)
                notch_half = y - 40
                if y >= 40 and abs(x - x_mid) <= notch_half:
                    if abs(x - x_mid) == notch_half and y <= 43:
                        pset(img, x, y, mp[0])
                    continue

                # Outer borders of ribbon tail
                if x == x_left or x == x_right or y == 25:
                    pset(img, x, y, mp[0])
                    continue

                # Ribbon surface shading: cast shadow under rosette head, bright fold over shelf, silk sheen below
                rel_x = x - x_left
                if y <= 28:
                    c = mp[1] if rel_x >= 3 else mp[2]
                elif y <= 30:
                    c = mp[3] if (is_left_tail and rel_x <= 3) else mp[2]
                elif y in (31, 32):
                    # 3/4 upward-facing ribbon step draping across projecting oak shelf
                    if is_left_tail:
                        c = rd[5] if rel_x <= 2 else rd[4]
                    else:
                        c = rd[4] if rel_x <= 2 else rd[3]
                elif y == 33:
                    # Crisp crease turn over front lip of shelf
                    c = mp[2] if not is_left_tail else mp[3]
                else:
                    # Free-hanging broad forked tail extending well below board (y=34..42)
                    # Delicate gold prize chevron stripe 2px above the swallowtail fork
                    fork_y = 39 + abs(x - x_mid)
                    if y == fork_y - 2:
                        c = yl[4] if (is_left_tail and rel_x <= 3) else yl[3]
                    elif is_left_tail:
                        if rel_x in (1, 2):
                            c = rd[4] if y <= 38 else rd[3]
                        elif rel_x in (3, 4):
                            c = rd[3]
                        else:
                            c = mp[3]
                    else:
                        if rel_x in (1, 2):
                            c = rd[3]
                        elif rel_x == 3:
                            c = mp[3]
                        else:
                            c = mp[2]
                pset(img, x, y, c)

        # Subtle cast shadow immediately to the right of each hanging tail on board/shelf
        for y in range(28, 34):
            if x_right + 1 <= 26:
                pset(img, x_right + 1, y, dw[1] if y not in (31, 32) else dw[3])

    draw_forked_tail(8, True)
    draw_forked_tail(17, False)

    # 6. Platter-Sized Crimson Prize Rosette with Pleated Round Head (y=8..27, x=5..26)
    cx, cy = 15.5, 17.6
    rx, ry = 10.3, 9.1

    # Drop shadow from thick rosette head onto dark oak board & upper tails
    for y in range(10, 29):
        for x in range(6, 27):
            nx = (x - (cx + 0.9)) / rx
            ny = (y - (cy + 1.3)) / ry
            if nx * nx + ny * ny <= 1.0:
                cur = img.getpixel((x, y))
                if cur in (dw[2], dw[3], dw[4]):
                    pset(img, x, y, dw[1])

    # Build pleated outer scalloped mask (14 radial accordion pleats symmetric left-to-right)
    rosette_mask = set()
    for y in range(7, 29):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            phi = theta + math.pi / 2.0
            scallop = 1.0 + 0.055 * math.cos(14.0 * phi)
            if r <= scallop:
                rosette_mask.add((x, y))

    # Also add 1px lower 3/4 ribbon thickness along bottom arc
    lower_rim = set()
    for (x, y) in list(rosette_mask):
        if y >= 21 and (x, y + 1) not in rosette_mask:
            rosette_mask.add((x, y + 1))
            lower_rim.add((x, y + 1))

    for (x, y) in rosette_mask:
        is_edge = any((x + dx, y + dy) not in rosette_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, mp[0])
            continue
        if (x, y) in lower_rim:
            pset(img, x, y, mp[1])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        r = math.hypot(dx, dy)

        # Central raised tournament medallion (shifted 0.4px upward for 3/4 relief)
        mdx = x - cx
        mdy = (y - (cy - 0.4)) * 1.12
        mr = math.hypot(mdx, mdy)

        # Lower-right 3D step shadow directly under protruding center medallion
        udx = x - (cx + 0.4)
        udy = (y - (cy + 0.6)) * 1.12
        ur = math.hypot(udx, udy)

        if mr <= 3.0:
            # Puffed crimson satin center button
            mlight = -0.65 * (mdx / 3.0) - 0.70 * (mdy / 3.0)
            if mlight > 0.55:
                c = rd[5]
            elif mlight > 0.15:
                c = rd[4]
            elif mlight > -0.25:
                c = rd[3]
            else:
                c = mp[2]
            pset(img, x, y, c)
            continue
        elif mr <= 4.15:
            # Gilded prize bezel ring around center button
            mlight = -0.65 * (mdx / 4.15) - 0.70 * (mdy / 4.15)
            if mlight > 0.45:
                c = yl[5]
            elif mlight > 0.05:
                c = yl[4]
            elif mlight > -0.35:
                c = yl[3]
            else:
                c = yl[2]
            pset(img, x, y, c)
            continue
        elif ur <= 4.45:
            # Deep crease ring around central medallion
            pset(img, x, y, mp[0] if (x >= 16 or y >= 18) else mp[1])
            continue

        # Radial accordion pleats across platter-sized crimson head
        theta = math.atan2(dy, dx)
        phi = theta + math.pi / 2.0
        pleat_wave = math.cos(14.0 * phi)
        pleat_slope = math.sin(14.0 * phi)
        global_light = -0.62 * dx - 0.78 * dy

        # Sharp radial pleat valley creases
        if pleat_wave < -0.62:
            c = mp[2] if global_light > 0.25 else mp[1]
        else:
            facet = global_light + 0.28 * pleat_slope
            # Extra top-plane highlight on upper 3/4 rim of pleats
            if dy < -0.58 and global_light > 0.1:
                facet += 0.25

            if facet > 0.72:
                c = rd[5]
            elif facet > 0.36:
                c = rd[4]
            elif facet > 0.02:
                c = rd[3]
            elif facet > -0.32:
                c = mp[3]
            elif facet > -0.65:
                c = mp[2]
            else:
                c = mp[1]

        pset(img, x, y, c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-pineapple-cooler", (32, 32), draw_pineapple_cooler()),
        ("fa-court-unicorn-statue", (32, 48), draw_unicorn_statue()),
        ("fa-tournament-rosette-board", (32, 48), draw_rosette_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(pathlib.Path(out_path), format="PNG")


if __name__ == "__main__":
    main()