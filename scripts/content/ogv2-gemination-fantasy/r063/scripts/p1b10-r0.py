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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def stamp_template(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in legend:
                put_px(img, x0 + dx, y0 + dy, legend[ch])


def draw_contact_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner_col: tuple[int, int, int, int],
    outer_col: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put_px(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, outer_col)


def outer_outline_4(
    interior: set[tuple[int, int]], w: int, h: int
) -> set[tuple[int, int]]:
    border: set[tuple[int, int]] = set()
    for x, y in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in interior:
                border.add((nx, ny))
    return border


def draw_spilled_chestnut_panier() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadows under downed basket and three spilled chestnuts
    for y in range(11, 25):
        for x in range(4, 26):
            # Tilted oval ground shadow beneath the basket's lower-left belly and mouth
            dx = x - 14.0
            dy = y - 18.0
            u = (dx * 0.78 + dy * 0.62) / 9.2
            v = (-dx * 0.62 + dy * 0.78) / 3.8
            d = u * u + v * v
            if d <= 0.62:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, ink[1])

    draw_contact_ellipse(img, 18.0, 21.2, 4.0, 1.8, ink[0], ink[1])
    draw_contact_ellipse(img, 13.0, 29.0, 4.2, 1.6, ink[0], ink[1])
    draw_contact_ellipse(img, 24.0, 28.0, 4.2, 1.6, ink[0], ink[1])

    # 2. 3D tapered harvest basket lying on its side (narrow base upper-left -> broad mouth front-right)
    c0x, c0y = 8.0, 7.6
    c1x, c1y = 18.0, 15.2
    ax = c1x - c0x
    ay = c1y - c0y
    alen = math.hypot(ax, ay)
    ux, uy = ax / alen, ay / alen  # Axis toward open mouth (down-right)
    nx, ny = -uy, ux               # Cross axis (down-left: +1 is shaded belly, -1 is top-right ridge)

    def mouth_coords(px_x: float, px_y: float) -> tuple[float, float, float]:
        rx_maj = 7.4
        ry_min = 4.1
        vx = px_x - c1x
        vy = px_y - c1y
        s_loc = (vx * nx + vy * ny) / rx_maj
        u_loc = (vx * ux + vy * uy) / ry_min
        return math.hypot(s_loc, u_loc), s_loc, u_loc

    basket_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    steps = 64
    for y in range(2, 25):
        for x in range(3, 28):
            mdist, ms, mu = mouth_coords(x, y)
            # Rolled braided mouth rim and hollow interior take front priority
            if mdist <= 1.05:
                if mdist >= 0.76:
                    # Thick braided wicker rim
                    braid = (x + y) % 2
                    if mu < 0.0 and ms < 0.35:
                        col = straw[5] if braid == 0 else straw[4]
                    elif ms < 0.25:
                        col = straw[4] if braid == 0 else straw[3]
                    else:
                        col = straw[2] if braid == 0 else straw[1]
                    basket_pixels[(x, y)] = col
                else:
                    # Hollow interior of the broad basket mouth
                    rib = int((ms + 1.2) * 4.5) % 2
                    if mu < -0.18:
                        col = darkwood[0] if ms < 0.1 else wood[0]
                    elif mu < 0.22:
                        col = wood[0] if rib == 0 else wood[1]
                    else:
                        col = straw[0] if rib == 0 else straw[1]
                    # Crisp dark overhang shadow line right below the upper inner lip
                    if mdist >= 0.62 and mu < 0.05:
                        col = darkwood[0]
                    basket_pixels[(x, y)] = col
                continue

            # Test tapered outer wicker wall slices from back narrow base to front rim
            best_t = -1.0
            best_s = 0.0
            for i in range(steps + 1):
                t = i / steps
                cx_t = c0x + t * ax
                cy_t = c0y + t * ay
                r_maj = 3.7 + 3.7 * (t ** 0.86) + 0.45 * math.sin(math.pi * t)
                r_min = 0.55 * r_maj
                vx = x - cx_t
                vy = y - cy_t
                s_val = (vx * nx + vy * ny) / r_maj
                u_val = (vx * ux + vy * uy) / r_min
                if s_val * s_val + u_val * u_val <= 1.0:
                    if t > best_t:
                        best_t = t
                        best_s = s_val

            if best_t >= 0.0:
                # 3/4 top-down lighting: top plane (-0.70 .. +0.12) catches bright top-left light;
                # lower-left wall (+0.15 .. +1.0) curves down into shadow.
                if best_s < -0.78:
                    shade = 2
                elif best_s < -0.48:
                    shade = 4
                elif best_s < 0.08:
                    shade = 5 if best_t < 0.72 else 4
                elif best_s < 0.42:
                    shade = 3
                elif best_s < 0.72:
                    shade = 2
                else:
                    shade = 1

                # Structural binding hoops at narrow base and mid-body + woven wicker checkerboard
                if best_t < 0.13 or (0.46 <= best_t <= 0.56):
                    col = cedar[min(6, shade + 1)] if (x + y) % 2 == 0 else straw[max(1, shade - 1)]
                else:
                    t_band = int(best_t * 11.0)
                    s_band = int((best_s + 1.05) * 5.0)
                    if (t_band + s_band) % 2 == 0:
                        col = straw[shade]
                    else:
                        col = cedar[shade] if s_band % 2 == 0 else straw[max(1, shade - 1)]
                basket_pixels[(x, y)] = col

    # Paint basket interior & outline the basket material in straw[0]
    for (x, y), col in basket_pixels.items():
        put_px(img, x, y, col)
    for x, y in outer_outline_4(set(basket_pixels.keys()), w, h):
        put_px(img, x, y, straw[0])

    # Crisp rim separation arc on the upper-left outer edge of the rolled mouth rim
    for y in range(8, 22):
        for x in range(11, 25):
            mdist, ms, mu = mouth_coords(x, y)
            if 1.02 <= mdist <= 1.15 and mu < -0.22:
                put_px(img, x, y, straw[0])

    # 3. Two leather shoulder straps uppermost on the top surface of the downed basket
    def draw_strap(
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        buckle_pos: tuple[int, int],
    ) -> None:
        pts: list[tuple[int, int]] = []
        for i in range(33):
            t = i / 32.0
            omt = 1.0 - t
            bx = omt * omt * p0[0] + 2 * omt * t * p1[0] + t * t * p2[0]
            by = omt * omt * p0[1] + 2 * omt * t * p1[1] + t * t * p2[1]
            ix, iy = int(round(bx)), int(round(by))
            pts.append((ix, iy))

        strap_fill: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for ix, iy in pts:
            # 2px thick leather strap: top row lit, bottom row mid-shaded
            strap_fill[(ix, iy)] = maple[5] if (ix + iy) % 3 == 0 else maple[4]
            strap_fill[(ix, iy + 1)] = maple[3]
        # Dark leather material outline (maple[0])
        for ox, oy in outer_outline_4(set(strap_fill.keys()), w, h):
            put_px(img, ox, oy, maple[0])
        for (sx, sy), col in strap_fill.items():
            put_px(img, sx, sy, col)
        # Anchor rivets at ends and brass buckle in the middle
        put_px(img, int(round(p0[0])), int(round(p0[1])), maple[1])
        put_px(img, int(round(p2[0])), int(round(p2[1])), maple[1])
        bx, by = buckle_pos
        put_px(img, bx, by, yellow[5])
        put_px(img, bx + 1, by, yellow[4])
        put_px(img, bx, by + 1, yellow[3])
        put_px(img, bx + 1, by + 1, yellow[2])

    # Far/upper-right strap and near/upper-left strap lying across the basket's top plane
    draw_strap((11.0, 5.0), (16.0, 4.8), (21.0, 8.5), (16, 5))
    draw_strap((7.0, 8.5), (11.8, 9.2), (16.0, 12.2), (11, 9))

    # 4. Three glossy chestnuts spilling from the broad mouth toward the viewer
    c_legend = {
        "O": darkwood[0],    # Darkest brown outline
        "D": darkwood[2],    # Deep shadow
        "1": floorwood[1],   # Rich mahogany shadow
        "2": floorwood[2],   # Mid chestnut brown
        "3": floorwood[3],   # Warm lit chestnut
        "4": floorwood[4],   # Gloss halo
        "G": cream[6],       # Crisp specular gloss highlight
        "g": cream[5],       # Secondary gloss pixel
        "H": cream[3],       # Pale matte chestnut hilum / base scar
        "h": cedar[4],       # Shaded edge of hilum scar
        "T": cream[4],       # Tiny pointed apex tuft
    }

    # Chestnut 1: mid-spill right over the lower mouth lip
    chestnut_1 = [
        "..OOOO..",
        ".O3432O.",
        "O3Gg321O",
        "O343221O",
        "OH3221DO",
        ".OHh1DOT",
        "..OOOO..",
    ]
    # Chestnut 2: tumbled forward-left toward viewer
    chestnut_2 = [
        "..OOOO..",
        ".O4332O.",
        "O3Gg321O",
        "OT3321hO",
        "O2221HHO",
        ".OD11hO.",
        "..OOOO..",
    ]
    # Chestnut 3: tumbled forward-right toward viewer
    chestnut_3 = [
        "..OOOO..",
        ".O3432OT",
        "O3Gg321O",
        "O333221O",
        "Oh2211DO",
        ".OHHhDO.",
        "..OOOO..",
    ]

    stamp_template(img, 14, 15, chestnut_1, c_legend)
    stamp_template(img, 9, 23, chestnut_2, c_legend)
    stamp_template(img, 20, 22, chestnut_3, c_legend)

    return img


def draw_pink_snapdragon_clump() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under the basal leaf clump
    draw_contact_ellipse(img, 15.5, 44.5, 11.0, 2.2, ink[0], ink[1])

    # 2. Helper to draw individual lance-shaped snapdragon leaves for the 3/4 basal clump
    def draw_leaf(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        half_w: float,
        tier: str,
    ) -> None:
        leaf_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        dx = x1 - x0
        dy = y1 - y0
        length = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux

        min_x = max(0, int(min(x0, x1) - half_w - 2))
        max_x = min(w - 1, int(max(x0, x1) + half_w + 2))
        min_y = max(0, int(min(y0, y1) - half_w - 2))
        max_y = min(h - 1, int(max(y0, y1) + half_w + 2))

        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                vx = px - x0
                vy = py - y0
                t = (vx * ux + vy * uy) / length
                if 0.0 <= t <= 1.0:
                    # Lanceolate leaf width profile: broadens quickly, tapers to pointed tip
                    profile = math.sin(math.pi * (t ** 0.78))
                    max_s = max(0.45, half_w * profile)
                    s = vx * nx + vy * ny
                    if abs(s) <= max_s:
                        # Top-left lighting across leaf blade
                        rel = s / max_s
                        if tier == "top":
                            if abs(rel) < 0.25 and t < 0.8:
                                col = foliage[6]
                            elif py <= y0 + t * dy:
                                col = foliage[5]
                            else:
                                col = foliage[4]
                        elif tier == "mid":
                            if py <= y0 + t * dy - 0.3:
                                col = foliage[5] if px < 18 else foliage[4]
                            elif abs(rel) < 0.25:
                                col = foliage[4]
                            else:
                                col = foliage[3] if px < 20 else foliage[2]
                        else:  # "front" cascading leaves
                            if t > 0.25 and py <= y0 + t * dy - 0.3:
                                col = foliage[4]
                            elif t < 0.3:
                                col = foliage[1]
                            else:
                                col = foliage[3] if rel < 0 else foliage[2]
                        leaf_px[(px, py)] = col

        for ox, oy in outer_outline_4(set(leaf_px.keys()), w, h):
            put_px(img, ox, oy, foliage[0])
        for (lx, ly), col in leaf_px.items():
            put_px(img, lx, ly, col)

    # Back/upper-plane leaves of the low clump (visible 3/4 top surface)
    draw_leaf(10, 37, 4, 32, 2.3, "top")
    draw_leaf(13, 37, 12, 31, 2.2, "top")
    draw_leaf(18, 37, 19, 31, 2.2, "top")
    draw_leaf(21, 37, 27, 32, 2.3, "top")

    # Side-spreading clump leaves
    draw_leaf(10, 39, 2, 36, 2.4, "mid")
    draw_leaf(21, 39, 29, 36, 2.4, "mid")
    draw_leaf(10, 40, 3, 41, 2.3, "mid")
    draw_leaf(21, 40, 28, 41, 2.3, "mid")

    # Sunlit upper-front rosette leaves (3/4 top plane)
    draw_leaf(11, 38, 6, 34, 2.2, "top")
    draw_leaf(16, 38, 16, 33, 2.3, "top")
    draw_leaf(20, 38, 25, 34, 2.2, "top")

    # Front cascading lower leaves (front face depth)
    draw_leaf(10, 40, 6, 44, 2.2, "front")
    draw_leaf(14, 40, 12, 45, 2.3, "front")
    draw_leaf(18, 40, 20, 45, 2.3, "front")
    draw_leaf(21, 40, 25, 44, 2.2, "front")

    # 3. Two stout vertical stems rising from the green clump
    def draw_stem(cx: int, y_top: int, y_bot: int) -> None:
        for y in range(y_top, y_bot + 1):
            put_px(img, cx - 2, y, foliage[0])
            put_px(img, cx - 1, y, foliage[4])
            put_px(img, cx, y, foliage[3])
            put_px(img, cx + 1, y, foliage[1])
            put_px(img, cx + 2, y, foliage[0])

    draw_stem(9, 4, 36)
    draw_stem(22, 8, 37)

    # 4. Snapdragon blossom & bud pixel templates
    b_legend = {
        "P": pink[0],      # Dark pink material outline
        "1": pink[1],      # Deep underside blossom shadow
        "2": pink[2],      # Shaded pink pouch
        "3": pink[3],      # Mid pink blossom body
        "4": pink[4],      # Soft light pink top plane
        "5": pink[5],      # Bright top-left petal highlight
        "Y": yellow[4],    # Golden snapdragon throat/palate
        "y": yellow[5],    # Bright throat highlight
        "F": foliage[0],   # Dark foliage calyx outline
        "g": foliage[2],   # Shaded calyx sepal
        "G": foliage[4],   # Lit calyx sepal
        "L": foliage[5],   # Bright apical bud tip
    }

    # Plump open blossoms sticking out sideways (7x6)
    blossom_left_lg = [
        ".PPPP..",
        "P5544PF",
        "P4y43GF",
        "P4332gF",
        ".P211P.",
        "..PPP..",
    ]
    blossom_right_lg = [
        "..PPPP.",
        "FP5443P",
        "FG34Y3P",
        "Fg3321P",
        ".P211P.",
        "..PPP..",
    ]

    # Slightly smaller upper-tier open sideways blossoms (6x5)
    blossom_left_sm = [
        ".PPP..",
        "P554PF",
        "P4Y3GF",
        "P321gF",
        ".PPP..",
    ]
    blossom_right_sm = [
        "..PPP.",
        "FP543P",
        "FG3Y2P",
        "Fg211P",
        "..PPP.",
    ]

    # Front-facing 3/4 pouched blossom for cylindrical depth on stout spikes (5x5)
    blossom_front = [
        ".PPP.",
        "P554P",
        "P4Y3P",
        "P321P",
        ".PPP.",
    ]

    # Closed buds tapering the spike tips
    bud_left_md = [
        ".PP..",
        "P54PF",
        "P32GF",
        ".PPF.",
    ]
    bud_right_md = [
        "..PP.",
        "FP43P",
        "FG21P",
        ".FPP.",
    ]
    bud_left_sm = [
        ".PP.",
        "P54F",
        ".PGF",
    ]
    bud_right_sm = [
        ".PP.",
        "F43P",
        "FgP.",
    ]
    tip_taper = [
        ".F.",
        "FLF",
        "FGF",
        "P5P",
        "P3P",
    ]

    # Left Spike (center x=9): 4 tiers of open sideways blossoms + tapering closed buds to y=2
    for cy, has_front in ((30, True), (25, False), (20, True)):
        stamp_template(img, 2, cy - 2, blossom_left_lg, b_legend)
        stamp_template(img, 9, cy - 2, blossom_right_lg, b_legend)
        if has_front:
            stamp_template(img, 7, cy - 1, blossom_front, b_legend)

    # Upper open tier on left spike
    stamp_template(img, 3, 13, blossom_left_sm, b_legend)
    stamp_template(img, 9, 13, blossom_right_sm, b_legend)

    # Tapering closed buds on left spike (y=2..12)
    stamp_template(img, 5, 9, bud_left_md, b_legend)
    stamp_template(img, 9, 9, bud_right_md, b_legend)
    stamp_template(img, 6, 6, bud_left_sm, b_legend)
    stamp_template(img, 9, 6, bud_right_sm, b_legend)
    stamp_template(img, 8, 2, tip_taper, b_legend)

    # Right Spike (center x=22): 3 lush tiers of open sideways blossoms + tapering closed buds to y=6
    for cy, has_front in ((31, True), (26, False), (21, True)):
        stamp_template(img, 16, cy - 2, blossom_left_lg, b_legend)
        stamp_template(img, 22, cy - 2, blossom_right_lg, b_legend)
        if has_front:
            stamp_template(img, 20, cy - 1, blossom_front, b_legend)

    # Upper open tier on right spike
    stamp_template(img, 17, 16, blossom_left_sm, b_legend)
    stamp_template(img, 22, 16, blossom_right_sm, b_legend)

    # Tapering closed buds on right spike (y=6..15)
    stamp_template(img, 18, 12, bud_left_md, b_legend)
    stamp_template(img, 22, 12, bud_right_md, b_legend)
    stamp_template(img, 19, 9, bud_left_sm, b_legend)
    stamp_template(img, 22, 9, bud_right_sm, b_legend)
    stamp_template(img, 21, 6, tip_taper, b_legend)

    # Tuck 2 small foreground clump leaves slightly over the stem bases for seamless grounding
    draw_leaf(9, 39, 7, 35, 1.6, "top")
    draw_leaf(22, 39, 24, 35, 1.6, "top")

    return img


def draw_patio_peach_fan() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    red = PAL["red"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under the central trunk & flared roots
    draw_contact_ellipse(img, 24.0, 28.5, 7.5, 2.0, ink[0], ink[1])

    # 2. Knee-high trunk dividing into two nearly horizontal limbs
    wood_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Stout vertical trunk (y=12..27) and root flare (y=25..28)
    for y in range(12, 28):
        half = 2 if y < 24 else (3 if y < 26 else 4)
        for dx in range(-half, half + 1):
            x = 24 + dx
            if dx <= -half + 1:
                col = wood[5] if (y % 3 != 0) else wood[4]
            elif dx == 0:
                col = wood[4] if (y % 2 == 0) else wood[3]
            elif dx == 1:
                col = wood[3] if y < 20 else wood[2]
            else:
                col = wood[1]
            wood_px[(x, y)] = col

    # Gnarled root toes at the base (3/4 top-lit ridges)
    for rx, ry, col in (
        (19, 28, wood[4]), (20, 28, wood[5]), (21, 28, wood[3]),
        (23, 28, wood[4]), (24, 29, wood[3]), (25, 28, wood[2]),
        (27, 28, wood[3]), (28, 28, wood[2]), (29, 28, wood[1]),
    ):
        wood_px[(rx, ry)] = col

    # Central fork saddle (x=21..27, y=10..13) showing top plane of the division
    for x in range(21, 28):
        wood_px[(x, 11)] = wood[6] if x <= 24 else wood[5]
        wood_px[(x, 12)] = wood[4] if x <= 24 else wood[3]
        wood_px[(x, 13)] = wood[2]

    # Two nearly horizontal limbs extending left (x=9..22) and right (x=26..39)
    for x in range(9, 23):
        # Gentle natural arch of 1px around mid-limb
        arch = -1 if 14 <= x <= 19 else 0
        yb = 11 + arch
        wood_px[(x, yb - 1)] = wood[6] if x < 18 else wood[5]  # Visible 3/4 top plane
        wood_px[(x, yb)] = wood[4] if (x % 3 != 0) else wood[3]
        wood_px[(x, yb + 1)] = wood[2] if x < 18 else wood[1]  # Shaded underside

    for x in range(26, 40):
        arch = -1 if 29 <= x <= 34 else 0
        yb = 11 + arch
        wood_px[(x, yb - 1)] = wood[5] if x < 34 else wood[4]  # Visible 3/4 top plane
        wood_px[(x, yb)] = wood[3]
        wood_px[(x, yb + 1)] = wood[1]                         # Shaded underside

    # Short fruiting spurs/twigs hanging right below the fork & inner limbs for the 3 peaches
    for sx, sy in ((17, 13), (17, 14), (24, 15), (24, 16), (31, 13), (31, 14)):
        wood_px[(sx, sy)] = wood[2]

    # Outline trunk & horizontal limbs in wood[0]
    for ox, oy in outer_outline_4(set(wood_px.keys()), w, h):
        put_px(img, ox, oy, wood[0])
    for (wx, wy), col in wood_px.items():
        put_px(img, wx, wy, col)

    # 3. Leafy tuft at each end (3/4 top-down canopy domes with pointed peach leaf clusters)
    def draw_leafy_tuft(side: str) -> None:
        if side == "left":
            puffs = [
                (8.5, 7.5, 4.8, 3.6),   # Upper-center top canopy
                (5.5, 10.5, 3.8, 3.5),  # Far-left puff
                (11.5, 9.8, 3.8, 3.2),  # Inner-right puff enveloping limb tip
                (7.0, 14.0, 4.2, 3.6),  # Lower-left hanging foliage
                (10.2, 13.5, 3.0, 3.2), # Lower-inner foliage (keeps x <= 13 below y=15)
            ]
            leaf_tips = [
                (2, 10), (3, 7), (6, 4), (10, 4), (13, 6),
                (3, 14), (5, 17), (8, 18), (11, 16),
            ]
            cx_ref, cy_ref = 8.0, 11.0
        else:
            puffs = [
                (39.0, 7.5, 4.8, 3.6),   # Upper-center top canopy
                (36.2, 9.8, 3.8, 3.2),   # Inner-left puff enveloping limb tip
                (42.0, 10.5, 3.8, 3.5),  # Far-right puff
                (37.5, 13.5, 3.0, 3.2),  # Lower-inner foliage (keeps x >= 35 below y=15)
                (40.8, 14.0, 4.2, 3.6),  # Lower-right hanging foliage
            ]
            leaf_tips = [
                (35, 6), (38, 4), (42, 4), (44, 7), (45, 10),
                (37, 16), (39, 18), (42, 17), (44, 14),
            ]
            cx_ref, cy_ref = 39.5, 11.0

        tuft_mask: set[tuple[int, int]] = set()
        for y in range(3, 20):
            for x in range(2, 46):
                for pcx, pcy, prx, pry in puffs:
                    if ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2 <= 1.0:
                        tuft_mask.add((x, y))
                        break

        for tx, ty in leaf_tips:
            tuft_mask.add((tx, ty))
            # Connect tip smoothly inward toward center
            ix = tx + (1 if tx < cx_ref else (-1 if tx > cx_ref else 0))
            iy = ty + (1 if ty < cy_ref else (-1 if ty > cy_ref else 0))
            tuft_mask.add((ix, iy))

        # Keep clear margin around the hanging peaches below y=14
        if side == "left":
            tuft_mask = {(x, y) for (x, y) in tuft_mask if not (y >= 14 and x >= 13)}
        else:
            tuft_mask = {(x, y) for (x, y) in tuft_mask if not (y >= 14 and x <= 34)}

        tuft_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for x, y in tuft_mask:
            # 3/4 top-down lighting from top-left + sub-cluster volume
            light = -(y - cy_ref) * 0.22 - (x - cx_ref) * 0.11
            # Local puff highlight bump
            bump = 0.0
            for pcx, pcy, prx, pry in puffs[:3]:
                d2 = ((x - (pcx - 0.8)) / (prx * 0.7)) ** 2 + ((y - (pcy - 0.8)) / (pry * 0.7)) ** 2
                if d2 < 1.0:
                    bump = max(bump, (1.0 - d2) * 0.55)
            val = light + bump
            if val > 0.85:
                col = foliage[6]
            elif val > 0.42:
                col = foliage[5]
            elif val > 0.02:
                col = foliage[4]
            elif val > -0.42:
                col = foliage[3]
            elif val > -0.82:
                col = foliage[2]
            else:
                col = foliage[1]

            # Subtle internal leaf-bunch texture notches
            if (x * 3 + y * 5) % 11 == 0 and y >= 10 and col != foliage[6]:
                idx = max(1, foliage.index(col) - 1)
                col = foliage[idx]
            tuft_px[(x, y)] = col

        # Let a 2px peek of the woody limb tuck naturally into the inner side of each tuft
        if side == "left":
            for lx, ly in ((13, 11), (14, 11), (14, 12)):
                tuft_px.pop((lx, ly), None)
        else:
            for lx, ly in ((33, 11), (34, 11), (33, 12)):
                tuft_px.pop((lx, ly), None)

        for ox, oy in outer_outline_4(set(tuft_px.keys()), w, h):
            put_px(img, ox, oy, foliage[0])
        for (fx, fy), col in tuft_px.items():
            put_px(img, fx, fy, col)

    draw_leafy_tuft("left")
    draw_leafy_tuft("right")

    # Small fresh leaf sprout near each inner limb without hiding the horizontal fork structure
    for lx, ly, col in (
        (19, 8, foliage[0]), (20, 8, foliage[0]),
        (19, 9, foliage[5]), (20, 9, foliage[4]), (18, 9, foliage[0]), (21, 9, foliage[0]),
        (28, 8, foliage[0]), (29, 8, foliage[0]),
        (28, 9, foliage[5]), (29, 9, foliage[3]), (27, 9, foliage[0]), (30, 9, foliage[0]),
    ):
        put_px(img, lx, ly, col)

    # 4. Three plump orange peaches hanging below the fork
    peach_legend = {
        "O": orange[0],   # Dark orange-brown material outline
        "1": orange[1],   # Deep shaded underside
        "2": orange[2],   # Shaded orange
        "3": orange[3],   # Mid ripe peach orange
        "4": orange[4],   # Warm lit peach orange
        "5": orange[5],   # Top-left peach highlight
        "R": red[3],      # Rosy peach cheek blush
        "F": foliage[0],  # Tiny stem-leaf outline
        "G": foliage[5],  # Tiny stem-leaf highlight
        "g": foliage[3],  # Tiny stem-leaf midtone
    }

    peach_left = [
        "FG.OO..",
        "FO543O.",
        "O55342O",
        "O54332O",
        "O432R1O",
        ".O2R1O.",
        "..OOO..",
    ]
    peach_center = [
        ".OO.GF.",
        "O543gOF",
        "O55342O",
        "O44332O",
        "O332R1O",
        ".O2R1O.",
        "..OOO..",
    ]
    peach_right = [
        "..OO.GF",
        ".O543OF",
        "O55342O",
        "O44332O",
        "O332R1O",
        ".O2R1O.",
        "..OOO..",
    ]

    # Positioned neatly below the fork (fork saddle is at y=10..13, x=21..27)
    stamp_template(img, 14, 15, peach_left, peach_legend)
    stamp_template(img, 21, 17, peach_center, peach_legend)
    stamp_template(img, 28, 15, peach_right, peach_legend)

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
            else:
                if (r, g, b) != (0, 0, 0):
                    px[x, y] = (0, 0, 0, 0)

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to satisfy PIL drawing availability cleanly
    _ = ImageDraw

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-spilled-chestnut-panier", (32, 32), draw_spilled_chestnut_panier()),
        ("fa-pink-snapdragon-clump", (32, 48), draw_pink_snapdragon_clump()),
        ("fa-patio-peach-fan", (48, 32), draw_patio_peach_fan()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()