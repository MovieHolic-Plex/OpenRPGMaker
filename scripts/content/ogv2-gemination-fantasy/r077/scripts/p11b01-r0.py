import math
import os
import random
import sys
from PIL import Image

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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def validate_sprite(img: Image.Image, exp_w: int, exp_h: int) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (exp_w, exp_h):
        raise ValueError(f"Expected size {(exp_w, exp_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_forked_camp_lounger() -> Image.Image:
    """48x32 low camp bed made from a Y-shaped forked log frame with woven rope lashing."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque ground contact shadow under low bed frame and cross-sleeper bolsters
    fill_rect(img, 3, 26, 11, 28, pave[0])
    fill_rect(img, 4, 26, 10, 27, ink[0])
    put_px(img, 3, 28, (0, 0, 0, 0))
    put_px(img, 11, 28, (0, 0, 0, 0))

    fill_rect(img, 35, 26, 43, 28, pave[0])
    fill_rect(img, 36, 26, 42, 27, ink[0])
    put_px(img, 35, 28, (0, 0, 0, 0))
    put_px(img, 43, 28, (0, 0, 0, 0))

    hline(img, 10, 36, 24, ink[0])
    hline(img, 10, 36, 25, ink[0])
    hline(img, 11, 35, 26, pave[0])

    # 2. Back ends of the two notched cross-sleeper timber bolsters (3/4 top-down recession)
    # Left bolster back section peeking behind the Y-stem
    fill_rect(img, 6, 4, 11, 9, wood[0])
    hline(img, 7, 10, 5, wood[5])
    put_px(img, 10, 5, wood[4])
    hline(img, 7, 10, 6, wood[4])
    hline(img, 7, 10, 7, wood[3])
    hline(img, 7, 10, 8, wood[2])

    # Right bolster back section peeking behind the back fork rail
    fill_rect(img, 37, 3, 42, 5, wood[0])
    hline(img, 38, 40, 4, wood[5])
    put_px(img, 41, 4, wood[3])

    # Helper functions for Y-fork upper and lower branch y-positions
    def upper_y(x: int) -> int:
        if x <= 8:
            return 9
        if x <= 10:
            return 8
        if x == 11:
            return 7
        if x <= 13:
            return 6
        return 5

    def lower_y(x: int) -> int:
        if x <= 8:
            return 14
        if x <= 10:
            return 15
        if x == 11:
            return 16
        if x <= 13:
            return 17
        return 18

    # 3. Upper Y-branch & straight horizontal back fork rail (x = 8..46)
    for x in range(8, 47):
        yt = upper_y(x)
        put_px(img, x, yt, cedar[0])
        put_px(img, x, yt + 1, cedar[5] if x % 5 != 0 else cedar[6])
        put_px(img, x, yt + 2, cedar[4] if (x + 2) % 6 != 0 else cedar[3])
        put_px(img, x, yt + 3, cedar[2])
        put_px(img, x, yt + 4, cedar[0])

    # Flat vertical saw-cut face at right tip of back fork rail (no rounded end)
    vline(img, 44, 6, 8, cedar[1])
    put_px(img, 45, 6, cedar[6])
    put_px(img, 45, 7, cedar[5])
    put_px(img, 45, 8, cedar[3])
    vline(img, 46, 5, 9, cedar[0])

    # Dark shadow inside the tight V-crotch notch before the webbing starts
    for x in (9, 10):
        for y in range(upper_y(x) + 5, lower_y(x)):
            put_px(img, x, y, ink[0])

    # 4. Foot spreader bar (lashed cross-brace holding the forks apart at x = 41..43)
    for y in range(9, 19):
        put_px(img, 41, y, cedar[1])
        put_px(img, 42, y, cedar[4] if y < 15 else cedar[3])
        put_px(img, 43, y, cedar[0])

    # 5. Woven ochre rope lashing stretched taut between the Y-forks (x = 11..40)
    for x in range(11, 41):
        y_start = upper_y(x) + 5
        y_end = lower_y(x) - 1
        vx = (x - 11) // 4
        in_v_rope = ((x - 11) % 4) in (0, 1)
        v_left = ((x - 11) % 4) == 0

        for y in range(y_start, y_end + 1):
            # Base dark open-weave crevice shadow
            put_px(img, x, y, yellow[0])

            in_h_rope = y in (10, 11, 13, 14, 16, 17)
            h_top = y in (10, 13, 16)
            hy = 0 if y <= 11 else (1 if y <= 14 else 2)

            if in_v_rope and not in_h_rope:
                if y == y_start:
                    col = yellow[2] if v_left else yellow[1]
                elif y == y_end:
                    col = yellow[3] if v_left else yellow[2]
                else:
                    col = yellow[4] if v_left else yellow[3]
                put_px(img, x, y, col)
            elif in_h_rope and not in_v_rope:
                # Shade slightly where horizontal strand tucks under adjacent vertical strand
                near_over_v = (((x - 11) % 4 == 3 and ((vx + 1 + hy) % 2 == 0)) or
                               ((x - 11) % 4 == 2 and ((vx + hy) % 2 == 0)))
                if near_over_v:
                    col = yellow[3] if h_top else yellow[2]
                else:
                    col = yellow[4] if h_top else yellow[3]
                put_px(img, x, y, col)
            elif in_v_rope and in_h_rope:
                # True basketweave over/under alternation
                v_over = ((vx + hy) % 2 == 0)
                if v_over:
                    if v_left:
                        col = yellow[5] if (not h_top and x < 31) else yellow[4]
                    else:
                        col = yellow[3]
                else:
                    if h_top:
                        col = yellow[5] if (v_left and x < 28) else yellow[4]
                    else:
                        col = straw[3] if not v_left else yellow[3]
                put_px(img, x, y, col)

    # Horizontal rope tie-off loops around the foot spreader pole (x = 41..43)
    for y_top in (10, 13, 16):
        put_px(img, 41, y_top, yellow[3])
        put_px(img, 42, y_top, yellow[5])
        put_px(img, 43, y_top, yellow[0])
        put_px(img, 41, y_top + 1, yellow[2])
        put_px(img, 42, y_top + 1, yellow[3])
        put_px(img, 43, y_top + 1, yellow[0])

    # 6. Front faces of the two notched cross-sleeper timber bolsters (flat-sawn ends)
    # Left sleeper block (x = 4..9, y = 19..26)
    fill_rect(img, 4, 19, 9, 26, wood[0])
    hline(img, 5, 8, 20, wood[4])
    fill_rect(img, 5, 21, 8, 25, wood[3])
    hline(img, 5, 7, 21, wood[5])
    put_px(img, 5, 22, wood[5])
    put_px(img, 6, 22, wood[4])
    put_px(img, 6, 23, wood[2])
    put_px(img, 7, 23, wood[2])
    hline(img, 5, 8, 25, wood[2])

    # Right sleeper block (x = 36..41, y = 22..26)
    fill_rect(img, 36, 22, 41, 26, wood[0])
    fill_rect(img, 37, 23, 40, 25, wood[3])
    hline(img, 37, 39, 23, wood[5])
    put_px(img, 37, 24, wood[4])
    put_px(img, 38, 24, wood[2])
    put_px(img, 39, 24, wood[2])
    hline(img, 37, 40, 25, wood[2])

    # 7. Thick Y-trunk base stem on the left (x = 2..8, y = 10..19) with flat vertical saw-cut end
    fill_rect(img, 2, 10, 8, 19, cedar[0])
    # Flat-sawn cross-section plane at x = 3..4 (strictly vertical edge at x = 2, no rounded end)
    fill_rect(img, 3, 11, 4, 18, cedar[5])
    put_px(img, 3, 11, cedar[6])
    put_px(img, 3, 12, cedar[6])
    put_px(img, 4, 12, cedar[6])
    put_px(img, 3, 14, cedar[3])
    put_px(img, 4, 14, cedar[3])
    put_px(img, 4, 15, cedar[4])
    put_px(img, 3, 17, cedar[4])
    put_px(img, 4, 17, cedar[3])
    put_px(img, 3, 18, cedar[3])
    put_px(img, 4, 18, cedar[2])
    vline(img, 5, 11, 18, cedar[2])
    put_px(img, 5, 11, cedar[3])

    # Bark cylindrical shading on Y-stem (x = 6..8) blending cleanly into upper and lower forks
    for x in range(6, 9):
        put_px(img, x, 10, cedar[0] if x < 8 else cedar[5])
        put_px(img, x, 11, cedar[6] if x == 6 else cedar[5])
        put_px(img, x, 12, cedar[5] if x < 8 else cedar[4])
        put_px(img, x, 13, cedar[4] if x < 8 else cedar[2])
        put_px(img, x, 14, cedar[4] if x < 8 else cedar[2])
        put_px(img, x, 15, cedar[3] if x != 7 else cedar[2])
        put_px(img, x, 16, cedar[3])
        put_px(img, x, 17, cedar[2])
        put_px(img, x, 18, cedar[1])
        put_px(img, x, 19, cedar[0])
    put_px(img, 8, 9, cedar[0])
    put_px(img, 8, 13, cedar[1])
    put_px(img, 8, 14, cedar[0])

    # 8. Lower Y-branch & straight horizontal front fork rail (x = 9..46)
    for x in range(9, 47):
        yb = lower_y(x)
        put_px(img, x, yb, cedar[0])
        put_px(img, x, yb + 1, cedar[5] if (x % 6 != 0 and x < 38) else cedar[6])
        put_px(img, x, yb + 2, cedar[4])
        put_px(img, x, yb + 3, cedar[3] if (x + 1) % 5 != 0 else cedar[2])
        put_px(img, x, yb + 4, cedar[1])
        put_px(img, x, yb + 5, cedar[0])

    # Flat vertical saw-cut face at right tip of front fork rail (no rounded end)
    vline(img, 44, 19, 22, cedar[1])
    put_px(img, 45, 19, cedar[6])
    put_px(img, 45, 20, cedar[5])
    put_px(img, 45, 21, cedar[3])
    put_px(img, 45, 22, cedar[4])
    vline(img, 46, 18, 23, cedar[0])

    # 9. Rhythmic ochre rope bindings wrapped visibly over both fork rails
    wrap_xs = [11, 15, 19, 23, 27, 31, 35, 39]
    for wx in wrap_xs:
        for dx in (0, 1):
            x = wx + dx
            yt = upper_y(x)
            put_px(img, x, yt, yellow[0])
            put_px(img, x, yt + 1, yellow[5] if dx == 0 else yellow[4])
            put_px(img, x, yt + 2, yellow[4] if dx == 0 else yellow[3])
            put_px(img, x, yt + 3, yellow[3] if dx == 0 else yellow[2])
            put_px(img, x, yt + 4, yellow[1])

            yb = lower_y(x)
            put_px(img, x, yb, yellow[2] if dx == 0 else yellow[1])
            put_px(img, x, yb + 1, yellow[5] if dx == 0 else yellow[4])
            put_px(img, x, yb + 2, yellow[4] if dx == 0 else yellow[3])
            put_px(img, x, yb + 3, yellow[3] if dx == 0 else yellow[2])
            put_px(img, x, yb + 4, yellow[1])
            put_px(img, x, yb + 5, yellow[0])

        # Crisp dark bark shadow next to each tight rope wrap
        if wx + 2 <= 40:
            put_px(img, wx + 2, upper_y(wx + 2) + 2, cedar[2])
            put_px(img, wx + 2, lower_y(wx + 2) + 2, cedar[2])
            put_px(img, wx + 2, lower_y(wx + 2) + 3, cedar[1])

    # Crisscross X-lashings binding the foot spreader pole (x = 41..43) to back and front rails
    for ry in (5, 18):
        h = 5 if ry == 5 else 6
        put_px(img, 41, ry, yellow[0])
        put_px(img, 42, ry, yellow[0])
        put_px(img, 43, ry, yellow[0])
        put_px(img, 41, ry + 1, yellow[5])
        put_px(img, 42, ry + 1, yellow[3])
        put_px(img, 43, ry + 1, yellow[4])
        put_px(img, 41, ry + 2, yellow[3])
        put_px(img, 42, ry + 2, yellow[5])
        put_px(img, 43, ry + 2, yellow[2])
        put_px(img, 41, ry + 3, yellow[4])
        put_px(img, 42, ry + 3, yellow[2])
        put_px(img, 43, ry + 3, yellow[3])
        if h == 6:
            put_px(img, 41, ry + 4, yellow[1])
            put_px(img, 42, ry + 4, yellow[1])
            put_px(img, 43, ry + 4, yellow[1])
        put_px(img, 41, ry + h - 1, yellow[0])
        put_px(img, 42, ry + h - 1, yellow[0])
        put_px(img, 43, ry + h - 1, yellow[0])

    return img


def draw_trail_porridge_bucket() -> Image.Image:
    """32x32 dark iron bucket with wire bail, filled to top with pale oat porridge, wooden ladle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft two-tone opaque ground contact shadow under the curved iron base
    for y in range(26, 31):
        for x in range(6, 26):
            d = ((x - 15.6) / 9.2) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 1.0:
                put_px(img, x, y, ink[0] if d <= 0.62 else pave[0])

    # 2. Plain dark iron tapered cylindrical bucket body (no marks, rivets, or bands)
    body_bounds: dict[int, tuple[int, int]] = {}
    for y in range(12, 27):
        t = (y - 12) / 14.0
        hw = 10.2 - 2.2 * t
        body_bounds[y] = (int(round(15.0 - hw)), int(round(15.0 + hw)))
    body_bounds[27] = (8, 22)
    body_bounds[28] = (9, 21)
    body_bounds[29] = (12, 18)

    for y in range(12, 30):
        xl, xr = body_bounds[y]
        hw = max(1.0, (xr - xl) / 2.0)
        xc = (xl + xr) / 2.0
        for x in range(xl, xr + 1):
            # Check if pixel is on the outer bottom/side outline of the iron bucket
            is_edge = (x == xl or x == xr or y == 29)
            if not is_edge and y >= 26:
                nxl, nxr = body_bounds[y + 1]
                if x < nxl or x > nxr:
                    is_edge = True
            if is_edge:
                put_px(img, x, y, kuro[0])
                continue

            # Smooth vertical cylindrical shading with top-left light source
            u = (x - xc) / hw
            if u < -0.72:
                col = kuro[2]
            elif u < -0.50:
                col = kuro[3]
            elif u < -0.22:
                col = kuro[5] if (-0.42 <= u <= -0.30 and y <= 26) else kuro[4]
            elif u < 0.14:
                col = kuro[3]
            elif u < 0.52:
                col = kuro[2]
            else:
                col = kuro[1]

            # Subtle bottom rounding above the base outline
            if y == 28 or (y == 27 and (x <= 9 or x >= 21)):
                if col in (kuro[4], kuro[5]):
                    col = kuro[3]
                elif col == kuro[3]:
                    col = kuro[2]
                else:
                    col = kuro[1]

            put_px(img, x, y, col)

    # 3. Rolled dark iron top rim & pale oat porridge filled right to the top
    def in_outer_rim(x: int, y: int) -> bool:
        top_half = ((x - 15.0) / 10.3) ** 2 + ((y - 12.0) / 4.3) ** 2 <= 1.0
        front_roll = y >= 12 and (((x - 15.0) / 10.3) ** 2 + ((y - 12.6) / 4.35) ** 2 <= 1.0)
        return top_half or front_roll

    def in_porridge(x: int, y: int) -> bool:
        return ((x - 15.0) / 8.4) ** 2 + ((y - 12.0) / 3.15) ** 2 <= 1.0

    # Cast shadow directly beneath the overhanging front rolled rim
    for x in range(6, 25):
        rim_ys = [y for y in range(12, 18) if in_outer_rim(x, y)]
        if rim_ys:
            yb = max(rim_ys)
            if yb + 1 <= 26:
                xl, xr = body_bounds[yb + 1]
                if xl < x < xr:
                    cur = img.getpixel((x, yb + 1))
                    put_px(img, x, yb + 1, kuro[2] if cur in (kuro[4], kuro[5]) else kuro[1])

    # Draw rolled rim
    for y in range(7, 18):
        for x in range(4, 27):
            if not in_outer_rim(x, y) or in_porridge(x, y):
                continue
            # Outer perimeter of rim
            on_top_outer = not in_outer_rim(x, y - 1) and y <= 12
            on_side_outer = (not in_outer_rim(x - 1, y) and x <= 7) or (not in_outer_rim(x + 1, y) and x >= 23)
            on_front_lip_bot = y >= 13 and not in_outer_rim(x, y + 1)

            if on_top_outer or on_side_outer:
                put_px(img, x, y, kuro[0])
            elif on_front_lip_bot:
                put_px(img, x, y, kuro[0] if x >= 18 or x <= 6 else kuro[1])
            else:
                # Metallic rolled rim highlight (brightest on top-left and front-left lip)
                if y >= 13 and 8 <= x <= 14:
                    put_px(img, x, y, kuro[6])
                elif x <= 15 and y <= 15:
                    put_px(img, x, y, kuro[5])
                elif x <= 20:
                    put_px(img, x, y, kuro[4])
                else:
                    put_px(img, x, y, kuro[3])

    # Fill inner opening to the brim with creamy pale oat porridge (asymmetrical soft mounds)
    for y in range(8, 17):
        for x in range(6, 25):
            if not in_porridge(x, y):
                continue
            edge_dist = 1.0 - (((x - 15.0) / 8.4) ** 2 + ((y - 12.0) / 3.15) ** 2)
            if edge_dist < 0.16:
                col = cream[2] if (x <= 12 and y <= 10) else cream[3]
            elif x <= 15 and y <= 12:
                col = cream[6] if (10 <= x <= 14 and 10 <= y <= 11) else cream[5]
            elif x <= 19 and y <= 13:
                col = cream[5]
            else:
                col = cream[4]
            put_px(img, x, y, col)

    # Organic asymmetrical porridge swirls/oat texture (zero face-like symmetry)
    for px, py in [(9, 12), (10, 12), (11, 13), (12, 12), (13, 12)]:
        put_px(img, px, py, cream[6])
    for px, py in [(12, 14), (13, 14), (14, 13), (9, 13), (19, 10), (20, 11)]:
        put_px(img, px, py, cream[3])

    # 4. Small outer side lug brackets & thin raised wire bail handle
    # Left lug on outer silhouette
    fill_rect(img, 3, 11, 4, 13, kuro[0])
    put_px(img, 4, 12, kuro[5])
    # Right lug on outer silhouette
    fill_rect(img, 26, 11, 27, 13, kuro[0])
    put_px(img, 26, 12, kuro[3])

    wire_core = [
        (4, 11), (4, 10), (4, 9),
        (5, 8), (5, 7),
        (6, 6), (7, 5),
        (8, 4), (9, 4),
        (10, 3), (11, 3),
        (12, 2), (13, 2), (14, 2), (15, 2), (16, 2), (17, 2), (18, 2),
        (19, 3), (20, 3),
        (21, 4), (22, 4),
        (23, 5), (24, 6),
        (25, 7), (25, 8),
        (26, 9), (26, 10), (26, 11),
    ]
    wire_set = set(wire_core)

    # Outline transparent 4-neighbors of wire core with steel[0]
    for wx, wy in wire_core:
        for nx, ny in ((wx - 1, wy), (wx + 1, wy), (wx, wy - 1), (wx, wy + 1)):
            if (nx, ny) not in wire_set and 0 <= nx < 32 and 0 <= ny < 32:
                if img.getpixel((nx, ny))[3] == 0:
                    put_px(img, nx, ny, steel[0])

    # Draw bright metallic wire core
    for wx, wy in wire_core:
        if 7 <= wx <= 15:
            wcol = steel[6]
        elif wx < 7 or wx <= 18:
            wcol = steel[5]
        elif wx <= 22:
            wcol = steel[4]
        else:
            wcol = steel[3]
        put_px(img, wx, wy, wcol)

    # 5. Wooden ladle submerged in right-center porridge with handle sticking diagonally up-right
    # Soft porridge displacement around submerged ladle bowl
    put_px(img, 14, 12, cream[6])
    put_px(img, 15, 11, cream[6])
    put_px(img, 14, 13, cream[2])
    put_px(img, 15, 14, cream[2])
    put_px(img, 16, 14, cream[2])

    # Dipped wooden ladle scoop holding a dollop of pale porridge
    put_px(img, 15, 12, wood[2])
    put_px(img, 15, 13, wood[1])
    put_px(img, 16, 13, wood[4])
    put_px(img, 17, 13, wood[5])
    put_px(img, 18, 13, wood[4])
    put_px(img, 19, 13, wood[2])
    put_px(img, 17, 14, wood[1])
    put_px(img, 18, 14, wood[1])
    put_px(img, 16, 11, wood[3])
    put_px(img, 17, 11, wood[2])
    # Creamy porridge resting inside the ladle scoop
    put_px(img, 16, 12, cream[6])
    put_px(img, 17, 12, cream[5])
    put_px(img, 18, 12, cream[4])

    # Wooden ladle handle shaft & carved end hook (rising from (19, 11..12) to (29, 2..4))
    ladle_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for i in range(10):
        lx = 19 + i
        ly = 11 - i
        ladle_core[(lx, ly)] = wood[6] if i >= 5 else wood[5]
        ladle_core[(lx, ly + 1)] = wood[4] if i >= 4 else wood[3]

    # Carved hook tip at top-right end of ladle handle
    ladle_core[(29, 2)] = wood[5]
    ladle_core[(29, 3)] = wood[4]
    ladle_core[(29, 4)] = wood[2]

    # Crisp wood[0] outline around the ladle handle (skipping submerged root inside scoop)
    for (lx, ly) in ladle_core:
        for nx, ny in ((lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)):
            if (nx, ny) not in ladle_core:
                if lx == 19 and nx <= 19 and ny >= 11:
                    continue
                put_px(img, nx, ny, wood[0])

    for (lx, ly), lcol in ladle_core.items():
        put_px(img, lx, ly, lcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forked-camp-lounger", 48, 32, draw_forked_camp_lounger()),
        ("fa-trail-porridge-bucket", 32, 32, draw_trail_porridge_bucket()),
    ]

    for sprite_id, exp_w, exp_h, sprite_img in sprites:
        validate_sprite(sprite_img, exp_w, exp_h)
        sprite_img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()