import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_overturned_barrow_wheel_rack() -> Image.Image:
    """48x32: A black iron wheelbarrow pan rests nose-down in a low oak cradle,
    with its single wheel above the rim and two empty handle sockets facing forward."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    CD = PAL["cedar"]
    K = PAL["kuro"]
    ST = PAL["steel"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath oak cradle
    hline(img, 5, 42, 30, PAV[0])
    hline(img, 3, 44, 29, PAV[0])
    hline(img, 4, 43, 28, INK[0])
    hline(img, 5, 11, 29, INK[0])
    hline(img, 36, 42, 29, INK[0])
    hline(img, 12, 35, 29, INK[0])

    # 2. Rear low oak cradle cross-rail & 3/4 receding side skids
    rect(img, 8, 15, 39, 18, W[0])
    hline(img, 9, 38, 16, W[4])
    hline(img, 9, 23, 16, W[5])
    hline(img, 9, 38, 17, W[2])

    # Left receding oak cradle arm (back x=7..10,y=15 -> front x=3..8,y=22)
    draw.polygon([(7, 15), (11, 15), (9, 22), (3, 22)], fill=W[0])
    draw.polygon([(8, 16), (10, 16), (8, 22), (4, 22)], fill=W[5])
    vline(img, 4, 19, 22, W[6])
    vline(img, 8, 17, 21, W[3])

    # Right receding oak cradle arm (back x=37..40,y=15 -> front x=39..44,y=22)
    draw.polygon([(36, 15), (40, 15), (44, 22), (38, 22)], fill=W[0])
    draw.polygon([(37, 16), (39, 16), (43, 22), (39, 22)], fill=W[3])
    vline(img, 39, 17, 21, W[4])
    vline(img, 43, 19, 22, W[2])

    # Rear oak rack uprights supporting wheel frame
    for ux, light_idx in ((14, 4), (31, 3)):
        rect(img, ux, 11, ux + 2, 16, W[0])
        vline(img, ux + 1, 12, 15, W[light_idx])

    # 3. Overturned black iron wheelbarrow pan pitched nose-down into cradle
    # Outer dark forged-iron silhouette (tapered upturned tub + downward-pitched rounded nose)
    pan_poly = [
        (13, 10), (34, 10),
        (38, 14), (39, 20),
        (36, 22), (29, 24), (18, 24), (11, 22),
        (8, 20), (9, 14),
    ]
    draw.polygon(pan_poly, fill=K[0])

    # Sloped iron side and front-nose walls (3/4 front face below top hull)
    draw.polygon([(10, 15), (37, 15), (38, 20), (29, 23), (18, 23), (9, 20)], fill=K[2])
    # Left wall lit from top-left
    draw.polygon([(10, 14), (17, 15), (17, 22), (11, 21), (9, 19)], fill=K[3])
    draw.polygon([(10, 14), (14, 14), (13, 20), (10, 19)], fill=K[4])
    # Right wall shaded darker
    draw.polygon([(30, 15), (37, 14), (38, 19), (36, 21), (30, 22)], fill=K[1])
    # Center downward-sloping nose wall
    draw.polygon([(18, 16), (29, 16), (29, 23), (18, 23)], fill=K[2])
    hline(img, 19, 24, 17, K[3])
    hline(img, 25, 29, 21, K[1])
    hline(img, 20, 27, 22, K[1])

    # Broad 3/4 top plane of the overturned black iron pan (y=11..16)
    draw.polygon([(14, 11), (33, 11), (36, 14), (30, 16), (17, 16), (11, 14)], fill=K[3])
    draw.polygon([(14, 11), (27, 11), (26, 15), (16, 15), (12, 13)], fill=K[4])
    hline(img, 15, 23, 11, K[5])
    hline(img, 13, 21, 12, K[5])
    hline(img, 14, 18, 12, ST[4])
    # Front-top hull brow highlight separating top plane from sloped nose/walls
    hline(img, 12, 17, 15, K[5])
    hline(img, 17, 25, 16, K[4])
    hline(img, 26, 31, 16, K[3])
    hline(img, 31, 35, 15, K[2])

    # Riveted forged-iron seam ribs across the overturned pan
    vline(img, 17, 12, 20, K[1])
    vline(img, 30, 12, 20, K[0])
    for ry in (13, 16, 19):
        px(img, 16, ry, K[5])
        px(img, 29, ry, K[3])

    # Heavy rolled iron rim around pan base (dipping nose-down at center y=23..24)
    for x in range(9, 39):
        if x < 13:
            ry = 20
        elif x < 18:
            ry = 21
        elif x <= 29:
            ry = 23
        elif x <= 34:
            ry = 21
        else:
            ry = 20
        col = K[5] if x < 18 else (K[4] if x < 26 else K[2])
        px(img, x, ry, col)
        px(img, x, ry + 1, K[0])

    # 4. Iron undercarriage wheel-fork struts arching up from pan to hold wheel axle
    # Left fork strut
    vline(img, 16, 6, 14, K[0])
    vline(img, 17, 5, 15, K[4])
    vline(img, 18, 6, 14, K[1])
    px(img, 17, 5, K[0])

    # 5. Single spoked wheel above the rim (3/4 thickness, cx=24, cy=6)
    cx, cy = 24, 6
    # 3/4 back-right tire thickness offset (+1 px right)
    for y in range(1, 12):
        for x in range(19, 32):
            dx = (x - (cx + 1)) / 6.1
            dy = (y - cy) / 5.2
            d = math.hypot(dx, dy)
            if 0.72 <= d <= 1.04 and x >= cx:
                px(img, x, y, K[0] if d >= 0.88 else K[1])

    # Main wheel face (iron tire + oak felloe + 8 oak spokes + iron hub, transparent spoke gaps)
    for y in range(1, 12):
        for x in range(18, 31):
            dx = (x - cx) / 6.1
            dy = (y - cy) / 5.2
            d = math.hypot(dx, dy)
            if d > 1.04:
                continue
            if d >= 0.87:
                px(img, x, y, K[0])
            elif d >= 0.70:
                if dx + dy < -0.35:
                    px(img, x, y, ST[4])
                elif dx + dy < 0.25:
                    px(img, x, y, K[4])
                else:
                    px(img, x, y, K[2])
            elif d >= 0.53:
                # Wooden felloe ring inside iron tire
                if dx + dy > 0.2:
                    px(img, x, y, CD[4])
                elif dx + dy < -0.2:
                    px(img, x, y, W[4])
                else:
                    px(img, x, y, W[3])
            elif d <= 0.26:
                px(img, x, y, K[4] if (x <= cx and y <= cy) else K[2])
            elif d <= 0.36:
                px(img, x, y, K[0])
            else:
                # 8 crisp 1px spokes; gaps stay transparent above the pan
                on_hv = (x == cx) or (y == cy)
                on_diag = abs(x - cx) == abs(y - cy)
                if on_hv or on_diag:
                    px(img, x, y, CD[4] if (x <= cx and y <= cy) else W[3])

    # Right fork strut & axle bolt clamping front-right side of wheel
    hline(img, 16, 18, 6, K[5])
    hline(img, 16, 18, 7, K[0])
    px(img, 24, 6, ST[5])
    vline(img, 30, 6, 14, K[0])
    vline(img, 31, 5, 15, K[3])
    vline(img, 32, 6, 14, K[0])
    px(img, 31, 5, K[0])
    hline(img, 29, 31, 6, K[4])
    hline(img, 29, 31, 7, K[1])

    # 6. Front low oak cradle beam with U-notch holding the pan's downward-tilted nose
    rect(img, 3, 22, 44, 28, W[0])
    # Top 3/4 edge of front oak beam (notched down at center x=19..28 so iron nose sits inside)
    hline(img, 4, 18, 23, W[5])
    hline(img, 4, 10, 23, CD[4])
    hline(img, 29, 43, 23, W[4])
    # Re-expose downward-pitched black iron nose resting inside the center oak saddle notch
    hline(img, 19, 28, 22, K[2])
    hline(img, 19, 23, 22, K[3])
    hline(img, 19, 28, 23, K[4])
    hline(img, 24, 28, 23, K[2])
    hline(img, 19, 28, 24, K[0])
    hline(img, 19, 28, 25, W[3])

    # Front vertical plank face of oak beam (y=24..27)
    for y in range(24, 28):
        for x in range(9, 39):
            if y == 24 and 19 <= x <= 28:
                continue
            if x < 19:
                col = W[4] if y == 24 else (W[3] if y < 27 else W[2])
            elif x < 30:
                col = W[3] if y == 25 else W[2]
            else:
                col = W[2] if y < 26 else W[1]
            px(img, x, y, col)

    # Wood grain lines & joinery pegs on front oak beam
    hline(img, 10, 17, 26, W[2])
    hline(img, 21, 28, 26, W[1])
    hline(img, 31, 37, 25, W[1])

    # Left & right stout corner oak end-grain blocks (x=4..8 and x=39..43)
    rect(img, 4, 23, 7, 27, W[4])
    hline(img, 4, 7, 23, CD[5])
    rect(img, 5, 25, 6, 26, W[2])
    vline(img, 8, 23, 27, W[0])

    rect(img, 40, 23, 43, 27, W[2])
    hline(img, 40, 43, 23, W[4])
    rect(img, 41, 25, 42, 26, W[1])
    vline(img, 39, 23, 27, W[0])

    # Wooden dowel pins
    px(img, 10, 25, CD[4])
    px(img, 37, 25, W[3])

    # 7. Two empty forged-iron handle sockets protruding & facing straight forward
    for sx in (11, 32):
        # Cast shadow on oak beam down-right of socket
        hline(img, sx + 1, sx + 5, 26, W[1])
        vline(img, sx + 5, 23, 25, W[1])

        # 3/4 upper iron barrel connecting back under pan rim
        rect(img, sx, 19, sx + 4, 21, K[0])
        hline(img, sx + 1, sx + 3, 19, K[4])
        px(img, sx + 1, 19, ST[4])
        hline(img, sx + 1, sx + 3, 20, K[5])
        px(img, sx + 3, 20, K[3])

        # Front circular/octagonal socket collar (5x5 at y=21..25)
        rect(img, sx, 21, sx + 4, 25, K[0])
        hline(img, sx + 1, sx + 3, 21, ST[4] if sx < 20 else K[5])
        vline(img, sx, 22, 24, K[4])
        vline(img, sx + 4, 22, 24, K[1])
        hline(img, sx + 1, sx + 3, 25, K[2])
        px(img, sx, 21, K[0])
        px(img, sx + 4, 21, K[0])

        # Deep empty hollow bore facing viewer (3x3 dark interior)
        rect(img, sx + 1, 22, sx + 3, 24, K[0])
        px(img, sx + 2, 23, INK[0])
        px(img, sx + 3, 24, K[2])  # Faint bottom-right inner lip catch-light

    return img


def draw_giants_brass_padlock() -> Image.Image:
    """32x32: A closed brass padlock stands on its broad flat base, with a thick black
    U-shaped shackle above and one deep keyhole in the rounded front."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    Y = PAL["yellow"]
    OR = PAL["orange"]
    K = PAL["kuro"]
    ST = PAL["steel"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Contact shadow beneath broad flat base
    hline(img, 6, 25, 30, PAV[0])
    hline(img, 4, 27, 29, PAV[0])
    hline(img, 5, 26, 30, INK[0])

    # 2. Thick black forged-iron U-shaped shackle (x=7..24, y=1..13, closed)
    for y in range(1, 14):
        for x in range(7, 25):
            # Upper curved U-arch centered at y=7, x=15.5
            if y <= 7:
                dx = (x - 15.5)
                dy = (y - 7.0) * 1.15
                r = math.hypot(dx, dy)
                if 3.6 <= r <= 8.6:
                    if r >= 7.6 or r <= 4.5:
                        px(img, x, y, K[0])
                    else:
                        # 3/4 top-left lighting across thick rounded iron bar
                        if y == 2 and 10 <= x <= 18:
                            px(img, x, y, ST[5] if 11 <= x <= 15 else K[5])
                        elif dx + dy < -3.0:
                            px(img, x, y, K[5])
                        elif dx + dy < 1.5:
                            px(img, x, y, K[3])
                        elif y >= 5 and 11 <= x <= 20:
                            px(img, x, y, K[1])
                        else:
                            px(img, x, y, K[2])
            else:
                # Straight thick vertical shackle legs plunging into brass body
                if 7 <= x <= 11:
                    shades = [K[0], K[4], K[5], K[3], K[0]]
                    px(img, x, y, shades[x - 7])
                elif 20 <= x <= 24:
                    shades = [K[0], K[3], K[4], K[1], K[0]]
                    px(img, x, y, shades[x - 20])

    # Clean specular glint on top-left shackle bend
    px(img, 10, 3, ST[5])
    px(img, 9, 4, K[5])

    # 3. Giant brass padlock body (x=4..27, y=11..29)
    # 3/4 Top plane (y=11..17, ~35% of body height, with curved front brow showing rounded front)
    for y in range(11, 18):
        if y == 11:
            x0, x1 = 7, 24
        elif y == 12:
            x0, x1 = 5, 26
        else:
            x0, x1 = 4, 27
        for x in range(x0, x1 + 1):
            if y == 11 or x == x0 or x == x1:
                px(img, x, y, Y[0])
            else:
                px(img, x, y, Y[4] if x < 19 else Y[3])

    # Shackle entry holes & heavy brass bushings on the 3/4 top plane
    for bx, leg_shades in ((7, [K[0], K[4], K[5], K[3], K[0]]), (20, [K[0], K[3], K[4], K[1], K[0]])):
        # Brass collar ring around hole
        hline(img, bx, bx + 4, 14, Y[5])
        px(img, bx - 1, 13, Y[2])
        px(img, bx + 5, 13, Y[5] if bx < 15 else Y[4])
        # Shackle leg seated cleanly into dark bore
        for i in range(5):
            px(img, bx + i, 11, leg_shades[i])
            px(img, bx + i, 12, leg_shades[i])
            px(img, bx + i, 13, K[0] if i in (0, 4) else leg_shades[i])

    # Top-left highlight patch on brass top plane
    hline(img, 12, 18, 12, Y[5])
    hline(img, 12, 16, 13, Y[5])

    # Rounded front face (y=15..26) with curved 3/4 front brow arc
    # Brow arc dips forward from y=15 at edges (x=5,26) down to y=17 across center (x=10..21)
    def brow_y(x: int) -> int:
        if x <= 6 or x >= 25:
            return 15
        if x <= 9 or x >= 22:
            return 16
        return 17

    for x in range(4, 28):
        by = brow_y(x)
        for y in range(by, 27):
            if x in (4, 27):
                px(img, x, y, Y[0])
                continue
            if y == by:
                # Gleaming 3/4 brow ridge between top plane and rounded front face
                if x <= 16:
                    px(img, x, y, Y[5])
                elif x <= 22:
                    px(img, x, y, Y[4])
                else:
                    px(img, x, y, Y[3])
            else:
                # Cylindrical horizontal shading across bulging rounded brass front
                if x <= 6:
                    col = Y[3]
                elif x <= 12:
                    col = Y[4] if y < 25 else Y[3]
                elif x <= 17:
                    col = Y[3]
                elif x <= 21:
                    col = Y[2]
                elif x <= 24:
                    col = Y[1]
                else:
                    col = OR[1] if y >= 21 else Y[1]
                # Soft specular sheen on upper-left rounded belly
                if 8 <= x <= 11 and by + 1 <= y <= by + 3:
                    col = Y[5]
                px(img, x, y, col)

    # Brass corner rivets on front bolsters
    for rx, ry in ((7, 18), (7, 24), (24, 18), (24, 24)):
        px(img, rx, ry, Y[5] if rx < 16 else Y[3])
        px(img, rx, ry + 1, Y[1] if rx < 16 else Y[0])

    # 4. Broad flat base flange (y=27..29, x=4..27) sitting squarely on ground
    hline(img, 4, 27, 27, Y[0])
    for x in range(5, 27):
        top_lip = Y[5] if x <= 11 else (Y[4] if x <= 18 else (Y[3] if x <= 22 else Y[2]))
        base_mid = Y[3] if x <= 12 else (Y[2] if x <= 19 else Y[1])
        px(img, x, 27, top_lip)
        px(img, x, 28, base_mid)
    px(img, 4, 28, Y[0])
    px(img, 27, 28, Y[0])
    hline(img, 4, 27, 29, Y[0])

    # 5. One deep keyhole centered in the rounded front (x=13..18, y=18..26)
    # Subtle raised brass escutcheon plate framing the keyhole
    hline(img, 13, 18, 18, Y[4])
    vline(img, 12, 19, 25, Y[4])
    vline(img, 19, 19, 25, Y[1])

    # Deep keyhole cutout: round upper bore (y=19..21), narrow waist (y=22), flared lower slot (y=23..25)
    keyhole_rows = {
        19: (14, 17),
        20: (13, 18),
        21: (14, 17),
        22: (15, 16),
        23: (14, 17),
        24: (14, 17),
        25: (14, 17),
    }
    for ky, (kx0, kx1) in keyhole_rows.items():
        for kx in range(kx0, kx1 + 1):
            # 1px dark brass inner side-wall on left shows deep faceplate thickness
            if kx == kx0:
                px(img, kx, ky, Y[0])
            elif kx == kx0 + 1 and ky in (19, 23):
                px(img, kx, ky, K[0])
            else:
                px(img, kx, ky, INK[0] if kx == kx0 + 1 else K[0])
        # Catch-light on right cut brass edge facing top-left light
        px(img, kx1 + 1, ky, Y[5] if ky <= 22 else Y[4])

    # Bright bottom inner rim catch-light of deep keyhole
    hline(img, 14, 17, 26, Y[5])

    return img


def draw_copper_hip_flask_stack() -> Image.Image:
    """32x16: Three flattened copper flasks lie across one another with their short necks
    pointing outward and a broad oval dent across the face of the top flask."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    OR = PAL["orange"]
    AK = PAL["aka"]
    Y = PAL["yellow"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque contact shadow under the stacked copper flasks
    hline(img, 5, 27, 14, INK[0])
    hline(img, 13, 26, 15, PAV[0])
    hline(img, 15, 24, 15, INK[0])
    px(img, 4, 13, PAV[0])
    px(img, 28, 14, PAV[0])

    # 2. Flask 1 (Bottom-left flattened copper flask, short neck pointing outward LEFT)
    # Body (x=4..16, y=5..13)
    f1_poly = [(5, 5), (15, 5), (16, 6), (16, 12), (15, 13), (5, 13), (4, 12), (4, 6)]
    draw.polygon(f1_poly, fill=AK[0])
    # 3/4 Top face (y=6..10)
    rect(img, 5, 6, 15, 10, AK[4])
    rect(img, 5, 6, 9, 8, OR[4])
    hline(img, 6, 8, 6, OR[5])
    # Cast shadow on right half of Flask 1 from Top Flask 3
    rect(img, 9, 6, 15, 10, AK[2])
    vline(img, 8, 6, 10, AK[3])
    # Front 3/4 thickness wall (y=11..12)
    hline(img, 5, 8, 10, OR[3])
    hline(img, 5, 8, 11, AK[3])
    hline(img, 9, 15, 11, AK[1])
    hline(img, 5, 15, 12, AK[1])
    hline(img, 5, 7, 12, AK[2])

    # Short Neck 1 pointing outward LEFT (x=0..4, y=7..10)
    rect(img, 1, 7, 4, 10, AK[0])
    hline(img, 2, 4, 8, OR[4])
    hline(img, 2, 4, 9, AK[3])
    # Rolled brass/copper cap rim at tip (x=0..1)
    vline(img, 0, 8, 9, OR[0])
    px(img, 1, 8, Y[4])
    px(img, 1, 9, OR[3])

    # 3. Flask 2 (Bottom-right flattened copper flask, short neck pointing outward RIGHT)
    # Body (x=15..27, y=6..14), slightly overlapping right tail of Flask 1
    f2_poly = [(16, 6), (26, 6), (27, 7), (27, 13), (26, 14), (16, 14), (15, 13), (15, 7)]
    draw.polygon(f2_poly, fill=AK[0])
    # 3/4 Top face (y=7..11)
    rect(img, 16, 7, 26, 11, AK[4])
    rect(img, 21, 7, 26, 9, OR[3])
    hline(img, 22, 25, 7, OR[4])
    # Cast shadow on left half of Flask 2 from Top Flask 3
    rect(img, 16, 7, 22, 11, AK[1])
    vline(img, 23, 8, 11, AK[3])
    # Front 3/4 thickness wall (y=12..13)
    hline(img, 22, 26, 11, OR[3])
    hline(img, 16, 22, 12, AK[1])
    hline(img, 23, 26, 12, AK[2])
    hline(img, 16, 26, 13, AK[1])

    # Short Neck 2 pointing outward RIGHT (x=27..31, y=8..11)
    rect(img, 27, 8, 30, 11, AK[0])
    hline(img, 27, 29, 9, OR[4])
    hline(img, 27, 29, 10, OR[2])
    # Rolled brass/copper cap rim at tip (x=30..31)
    vline(img, 31, 9, 10, OR[0])
    px(img, 30, 9, Y[4])
    px(img, 30, 10, OR[3])

    # 4. Flask 3 (Top flattened copper flask lying across both, short neck pointing UP-LEFT)
    # Short Neck 3 pointing outward UP-LEFT (x=11..15, y=0..3)
    hline(img, 12, 14, 0, OR[0])
    rect(img, 11, 1, 15, 3, OR[0])
    px(img, 12, 1, Y[5])
    px(img, 13, 1, Y[4])
    px(img, 14, 1, OR[3])
    px(img, 12, 2, OR[4])
    px(img, 13, 2, OR[3])
    px(img, 14, 2, OR[2])

    # Body of Top Flask 3 lying across center (x=9..22, y=3..12)
    f3_poly = [
        (11, 3), (20, 3),
        (22, 5), (22, 11),
        (20, 12), (11, 12),
        (9, 11), (9, 5),
    ]
    draw.polygon(f3_poly, fill=OR[0])

    # 3/4 Top plane of Top Flask 3 (x=10..21, y=4..9)
    for y in range(4, 10):
        x0 = 11 if y == 4 else 10
        x1 = 20 if y == 4 else 21
        for x in range(x0, x1 + 1):
            if x + y <= 16:
                col = OR[5]
            elif x + y <= 21:
                col = OR[4]
            elif x <= 19 and y <= 8:
                col = OR[3]
            else:
                col = OR[2]
            px(img, x, y, col)

    # Neck base collar blend at top shoulder (y=3..4)
    px(img, 12, 3, OR[4])
    px(img, 13, 3, OR[3])
    px(img, 14, 3, OR[2])

    # Front 3/4 thickness wall of Top Flask 3 (y=10..11, above OR[0] bottom outline at y=12)
    hline(img, 10, 14, 9, OR[4])
    hline(img, 15, 20, 9, OR[3])
    hline(img, 10, 14, 10, OR[3])
    hline(img, 15, 19, 10, OR[2])
    hline(img, 20, 21, 10, OR[1])
    hline(img, 10, 14, 11, OR[2])
    hline(img, 15, 21, 11, OR[1])
    px(img, 10, 11, OR[0])
    px(img, 21, 11, OR[0])

    # 5. Broad oval dent across the face of the top flask (x=12..19, y=5..8)
    # Concave top-left inner wall shaded dark; concave bottom-right inner slope lit bright
    dent_pixels = {
        # y=5 (upper concave shadow rim)
        (13, 5): OR[1], (14, 5): OR[0], (15, 5): OR[1], (16, 5): OR[1], (17, 5): OR[2], (18, 5): OR[2],
        # y=6 (upper-middle sunken basin)
        (12, 6): OR[1], (13, 6): OR[1], (14, 6): OR[2], (15, 6): OR[2],
        (16, 6): OR[3], (17, 6): OR[3], (18, 6): OR[4], (19, 6): OR[3],
        # y=7 (lower-middle concave slope catching top-left light)
        (12, 7): OR[2], (13, 7): OR[2], (14, 7): OR[3], (15, 7): OR[4],
        (16, 7): OR[4], (17, 7): OR[5], (18, 7): OR[5], (19, 7): OR[4],
        # y=8 (lower-right bright concave lip)
        (13, 8): OR[3], (14, 8): OR[4], (15, 8): OR[5], (16, 8): OR[5], (17, 8): OR[5], (18, 8): OR[4],
    }
    for (dx, dy), dcol in dent_pixels.items():
        px(img, dx, dy, dcol)

    # Outer shoulder contrast around bottom-right of dent so the concave rim pops at 1x
    hline(img, 15, 19, 9, OR[2])
    px(img, 20, 7, OR[2])
    px(img, 20, 8, OR[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-overturned-barrow-wheel-rack", (48, 32), draw_overturned_barrow_wheel_rack()),
        ("fa-giants-brass-padlock", (32, 32), draw_giants_brass_padlock()),
        ("fa-copper-hip-flask-stack", (32, 16), draw_copper_hip_flask_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()