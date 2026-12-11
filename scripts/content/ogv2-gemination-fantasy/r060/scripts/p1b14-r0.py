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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, col)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def draw_bard_foot_clapper() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    brick = PAL["brick"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow under the low base
    hline(img, 3, 29, 15, pavement[0])
    hline(img, 5, 27, 15, ink[0])
    put_px(img, 2, 14, pavement[0])
    put_px(img, 30, 14, pavement[0])

    # Low base plinth (dark stained walnut, wood ramp) with visible 3/4 side ledges
    hline(img, 2, 3, 11, wood[0])
    vline(img, 1, 12, 13, wood[0])
    hline(img, 2, 3, 12, wood[5])
    hline(img, 2, 3, 13, wood[3])

    put_px(img, 29, 11, wood[0])
    vline(img, 30, 12, 13, wood[0])
    put_px(img, 29, 12, wood[3])
    hline(img, 28, 29, 13, wood[1])

    for x in range(4, 28):
        if x < 12:
            c = wood[5] if 6 <= x <= 8 else wood[4]
        elif x < 20:
            c = wood[3]
        elif x < 25:
            c = wood[2]
        else:
            c = wood[1]
        put_px(img, x, 13, c)
    hline(img, 2, 29, 14, wood[0])

    # Lower broad oak clapper board (cedar ramp) resting flat on the low base
    vline(img, 4, 11, 12, cedar[0])
    for x in range(5, 26):
        top_c = cedar[5] if x < 13 else (cedar[4] if x < 20 else cedar[3])
        bot_c = cedar[3] if x < 12 else (cedar[2] if x < 20 else cedar[1])
        put_px(img, x, 11, top_c)
        put_px(img, x, 12, bot_c)
    # Visible 3/4 right-front lip and bevel of the lower board
    put_px(img, 26, 10, cedar[4])
    put_px(img, 26, 11, cedar[3])
    put_px(img, 26, 12, cedar[1])
    put_px(img, 27, 9, cedar[0])
    put_px(img, 27, 10, cedar[3])
    put_px(img, 27, 11, cedar[2])
    put_px(img, 27, 12, cedar[0])
    vline(img, 28, 10, 12, cedar[0])

    # Dark wedge of space widening from rear hinge toward front clapping ends
    for x in range(10, 15):
        put_px(img, x, 10, darkwood[0])
    for x in range(15, 21):
        put_px(img, x, 9, darkwood[0])
        put_px(img, x, 10, darkwood[1])
    for x in range(21, 26):
        put_px(img, x, 8, darkwood[0])
        put_px(img, x, 9, darkwood[0])
        put_px(img, x, 10, darkwood[1])
    put_px(img, 26, 8, darkwood[0])
    put_px(img, 26, 9, darkwood[1])
    put_px(img, 27, 8, darkwood[0])

    # Raised upper broad oak clapper board (cedar ramp) with broad 3/4 top plane
    for x in range(5, 27):
        if x <= 9:
            yt, yb = 4, 10
        elif x <= 14:
            yt, yb = 3, 9
        elif x <= 20:
            yt, yb = 2, 8
        else:
            yt, yb = 1, 7

        put_px(img, x, yt, cedar[0])
        # Broad 3/4 top plane (4px interior + front edge bevel)
        put_px(img, x, yt + 1, cedar[6] if x < 17 else cedar[5])
        put_px(img, x, yt + 2, cedar[5] if (x + yt) % 5 != 0 else cedar[6])
        put_px(img, x, yt + 3, cedar[4] if (x % 6 != 2) else cedar[3])
        put_px(img, x, yt + 4, cedar[6] if x < 22 else cedar[5])
        # Front face thickness of upper board
        put_px(img, x, yb - 1, cedar[3] if x < 19 else cedar[2])
        put_px(img, x, yb, cedar[0])

    # 3/4 angled right front end of upper oak board
    put_px(img, 26, 1, cedar[0])
    put_px(img, 27, 2, cedar[0])
    put_px(img, 27, 3, cedar[4])
    put_px(img, 27, 4, cedar[3])
    put_px(img, 27, 5, cedar[2])
    put_px(img, 27, 6, cedar[2])
    put_px(img, 27, 7, cedar[0])
    vline(img, 28, 3, 6, cedar[0])

    # Rear steel hinge sharing both oak boards on the left
    vline(img, 3, 5, 10, steel[0])
    put_px(img, 4, 4, steel[0])
    put_px(img, 4, 11, steel[0])
    barrel_shades = [steel[5], steel[6], steel[4], steel[3], steel[2], steel[1]]
    for dy, sc in enumerate(barrel_shades):
        put_px(img, 4, 5 + dy, sc)

    # Upper hinge straps across top plane of upper board
    hline(img, 5, 8, 5, steel[4])
    hline(img, 5, 8, 6, steel[2])
    put_px(img, 7, 5, steel[6])
    put_px(img, 9, 5, steel[0])
    hline(img, 5, 8, 7, steel[3])
    hline(img, 5, 7, 8, steel[1])
    put_px(img, 7, 7, steel[5])
    put_px(img, 8, 8, steel[0])

    # Lower hinge leaf gripping the lower board
    hline(img, 5, 7, 10, steel[2])
    hline(img, 5, 7, 11, steel[3])
    put_px(img, 6, 11, steel[5])
    put_px(img, 8, 10, steel[0])
    put_px(img, 8, 11, steel[0])

    # Subtle contact cast shadow around leather loop on the oak top plane
    vline(img, 14, 3, 6, cedar[3])
    put_px(img, 14, 5, cedar[2])
    vline(img, 21, 3, 5, cedar[3])

    # Thick leather toe loop (brick ramp) arching over the raised upper board
    hline(img, 16, 19, 0, brick[0])
    put_px(img, 15, 1, brick[0])
    put_px(img, 20, 1, brick[0])

    # Hollow entry opening on the rear-facing mouth of the raised toe loop
    put_px(img, 15, 2, brick[4])
    vline(img, 15, 3, 5, darkwood[0])
    put_px(img, 15, 6, darkwood[1])
    put_px(img, 15, 7, brick[0])

    # Arched thick saddle-leather strap body
    for x in range(16, 20):
        for y in range(1, 7):
            if x == 16 and 3 <= y <= 5:
                c = brick[1]
            elif y <= 2:
                c = brick[5] if x <= 18 else brick[4]
            elif y <= 4:
                c = brick[4] if x <= 18 else brick[3]
            else:
                c = brick[3] if x <= 18 else brick[2]
            put_px(img, x, y, c)

    # Stitched highlight and outer right outline of leather loop
    put_px(img, 17, 1, brick[6])
    put_px(img, 18, 1, brick[6])
    vline(img, 20, 2, 7, brick[0])

    # Front fastening tab riveted to the upper board's front face
    hline(img, 16, 19, 7, brick[2])
    put_px(img, 17, 7, yellow[5])
    put_px(img, 19, 7, yellow[4])
    hline(img, 16, 19, 8, brick[0])

    return img


def draw_barrel_stave_fiddle_case() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow on the floor
    hline(img, 7, 25, 45, pavement[0])
    hline(img, 9, 23, 45, ink[0])
    hline(img, 10, 23, 46, pavement[0])
    hline(img, 12, 20, 46, ink[0])

    # Silhouette half-bounds [xL, xR] by y: rounded shoulders, pinched waist, broad lower bout
    bounds: dict[int, tuple[int, int]] = {}
    for y in range(1, 45):
        if y == 1:
            xl = 12
        elif y == 2:
            xl = 10
        elif y == 3:
            xl = 8
        elif y == 4:
            xl = 7
        elif 5 <= y <= 16:
            xl = 6
        elif y == 17:
            xl = 7
        elif y == 18:
            xl = 8
        elif 19 <= y <= 22:
            xl = 9
        elif y == 23:
            xl = 8
        elif y == 24:
            xl = 6
        elif y == 25:
            xl = 5
        elif y == 26:
            xl = 4
        elif 27 <= y <= 39:
            xl = 3
        elif y == 40:
            xl = 4
        elif y == 41:
            xl = 5
        elif y == 42:
            xl = 6
        elif y == 43:
            xl = 8
        else:
            xl = 10
        bounds[y] = (xl, 31 - xl)

    # Front face horizontal span (exposing 3/4 hip top planes at y=23..29 where lower bout flares)
    front_bounds: dict[int, tuple[int, int]] = {}
    for y in range(1, 45):
        xl, xr = bounds[y]
        if y == 23:
            fxl = 9
        elif y == 24:
            fxl = 9
        elif y == 25:
            fxl = 8
        elif y == 26:
            fxl = 7
        elif y == 27:
            fxl = 6
        elif y == 28:
            fxl = 5
        elif y == 29:
            fxl = 4
        else:
            fxl = xl
        front_bounds[y] = (fxl, 31 - fxl)

    mask = [[False] * 32 for _ in range(48)]
    for y, (xl, xr) in bounds.items():
        for x in range(xl, xr + 1):
            mask[y][x] = True

    def is_outline(px_x: int, px_y: int) -> bool:
        for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
            if nx < 0 or nx >= 32 or ny < 0 or ny >= 48 or not mask[ny][nx]:
                return True
        return False

    # Curved front rim separating the 3/4 top plane (y=1..13) from the convex front face
    def top_plane_rim_y(px_x: int) -> int:
        u_t = (px_x - 15.5) / 9.5
        val = max(0.0, 1.0 - 0.72 * u_t * u_t)
        return int(round(9.2 + 3.8 * math.sqrt(val)))

    stave_norms = [-0.64, -0.32, 0.0, 0.32, 0.64]

    # Render coopered wooden body (top plane, lower-bout hip top planes, and convex front staves)
    for y in range(1, 45):
        xl, xr = bounds[y]
        fxl, fxr = front_bounds[y]
        half_w = max(1.0, (fxr - fxl) / 2.0)
        seams_x = {int(round(15.5 + us * half_w)) for us in stave_norms}

        for x in range(xl, xr + 1):
            if is_outline(x, y):
                put_px(img, x, y, cha[0])
                continue

            rim_y = top_plane_rim_y(x)

            # 1) Upper 3/4 top plane (crown & rounded shoulders against the wall)
            if y < rim_y:
                u_t = (x - 15.5) / 9.5
                seam_lid_y = rim_y - 5
                top_seams = {int(round(15.5 + us * 8.5)) for us in stave_norms}
                if y == seam_lid_y:
                    col = cha[1] if u_t > 0.2 else cha[2]
                elif y == seam_lid_y + 1:
                    col = cha[7] if u_t < 0.15 else cha[6]
                elif x in top_seams:
                    col = cha[3] if u_t < 0.2 else cha[2]
                else:
                    if u_t < -0.2:
                        col = cha[7] if y >= seam_lid_y else cha[6]
                    elif u_t < 0.35:
                        col = cha[6] if y >= seam_lid_y else cha[5]
                    else:
                        col = cha[5] if y >= seam_lid_y else cha[4]
                put_px(img, x, y, col)
                continue

            if y == rim_y:
                u_t = (x - 15.5) / 9.5
                col = cha[7] if u_t < 0.2 else (cha[6] if u_t < 0.65 else cha[4])
                put_px(img, x, y, col)
                continue

            # 2) Secondary 3/4 upward-facing hip planes where broad lower bout flares below waist
            if 23 <= y <= 29 and (x < fxl or x > fxr):
                if x < fxl:
                    col = cha[7] if x == fxl - 1 else cha[6]
                else:
                    col = cha[4] if x == fxr + 1 else cha[3]
                put_px(img, x, y, col)
                continue

            # 3) Convex coopered barrel-stave front face
            u = (x - 15.5) / half_w
            if u < -0.72:
                idx = 4
            elif u < -0.15:
                idx = 6 if y < 29 else 5
            elif u < 0.24:
                idx = 5 if y < 28 else 4
            elif u < 0.58:
                idx = 3
            elif u < 0.82:
                idx = 2
            else:
                idx = 1

            # Subtle vertical wood grain variation
            if ((x * 7 + (y // 4)) % 11 == 0) and -0.6 < u < 0.45:
                idx = min(7, idx + 1)
            elif ((x * 5 + (y // 3)) % 13 == 0) and u > -0.5:
                idx = max(1, idx - 1)

            # Crisp hip front-edge catchlight on left flare
            if 24 <= y <= 29 and x == fxl:
                idx = 7

            # Stave grooves & adjacent plank bevel highlights
            if x in seams_x and (fxl + 1) < x < (fxr - 1):
                idx = 2 if u < 0.0 else 1
            elif (x - 1) in seams_x and (fxl + 1) < x < (fxr - 1) and u < 0.5:
                idx = min(7, idx + 1)

            # Bottom coopered chime rim near floor
            if y >= 42 and not is_outline(x, y + 1):
                idx = max(1, idx - 1)

            put_px(img, x, y, cha[idx])

    # Two heavy curved brass bands across the convex front (yellow ramp)
    def draw_brass_band(y_edge_base: float, curve_amp: float, height: int, rivet_norms: list[float]) -> None:
        # First draw 1px cast shadow immediately beneath the band on the wooden staves
        for x in range(3, 29):
            # Estimate local normalized u at target row
            approx_y = int(round(y_edge_base + curve_amp + height))
            if approx_y not in bounds:
                continue
            xl_s, xr_s = bounds[approx_y]
            hw_s = max(1.0, (xr_s - xl_s) / 2.0)
            u = max(-1.0, min(1.0, (x - 15.5) / hw_s))
            yb = int(round(y_edge_base + curve_amp * (1.0 - u * u)))
            sy = yb + height
            if 1 <= sy <= 44 and mask[sy][x] and not is_outline(x, sy):
                put_px(img, x, sy, cha[1] if u < 0.25 else cha[0])

        # Draw metallic band with yellow[0] material outline
        for x in range(3, 29):
            mid_y = int(round(y_edge_base + curve_amp * 0.5 + height * 0.5))
            if mid_y not in bounds:
                continue
            xl_b, xr_b = bounds[mid_y]
            hw_b = max(1.0, (xr_b - xl_b) / 2.0)
            u = max(-1.0, min(1.0, (x - 15.5) / hw_b))
            yb = int(round(y_edge_base + curve_amp * (1.0 - u * u)))

            for dy in range(height):
                py = yb + dy
                if not (1 <= py <= 44 and mask[py][x]):
                    continue
                if dy == 0 or dy == height - 1 or is_outline(x, py):
                    put_px(img, x, py, yellow[0])
                else:
                    if -0.55 <= u <= -0.15:
                        c = yellow[5] if dy == 1 else yellow[4]
                    elif -0.82 <= u < -0.55 or -0.15 < u <= 0.20:
                        c = yellow[4] if dy == 1 else yellow[3]
                    elif u < -0.82 or 0.20 < u <= 0.55:
                        c = yellow[3] if dy == 1 else yellow[2]
                    else:
                        c = yellow[2] if dy == 1 else yellow[1]
                    put_px(img, x, py, c)

        # Raised brass rivets on each coopered stave
        mid_y = int(round(y_edge_base + curve_amp * 0.5 + height * 0.5))
        xl_r, xr_r = bounds[mid_y]
        hw_r = max(1.0, (xr_r - xl_r) / 2.0)
        for ur in rivet_norms:
            rx = int(round(15.5 + ur * hw_r))
            u = max(-1.0, min(1.0, (rx - 15.5) / hw_r))
            ry = int(round(y_edge_base + curve_amp * (1.0 - u * u))) + (height // 2)
            if 1 <= ry <= 44 and mask[ry][rx] and not is_outline(rx, ry):
                put_px(img, rx, ry, yellow[5] if u < 0.35 else yellow[4])
                if rx + 1 < 31 and mask[ry][rx + 1] and not is_outline(rx + 1, ry):
                    put_px(img, rx + 1, ry, yellow[1])

    draw_brass_band(13.5, 2.0, 4, [-0.48, -0.16, 0.16, 0.48])
    draw_brass_band(31.5, 2.5, 5, [-0.78, -0.48, -0.16, 0.16, 0.48, 0.78])

    return img


def draw_beer_foam_chalkboard() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    white = PAL["white"]
    kuro = PAL["kuro"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow under freestanding feet and mug board
    hline(img, 3, 24, 45, pavement[0])
    hline(img, 5, 21, 45, ink[0])
    hline(img, 4, 9, 46, pavement[0])
    hline(img, 5, 8, 46, ink[0])
    hline(img, 14, 21, 46, pavement[0])
    hline(img, 16, 19, 46, ink[0])
    hline(img, 22, 25, 43, pavement[0])
    hline(img, 22, 24, 44, pavement[0])

    # Rear right stabilizer foot & 3/4 oak side slab backing (cedar ramp)
    fill_rect(img, 22, 39, 24, 42, cedar[0])
    hline(img, 22, 23, 40, cedar[3])
    hline(img, 22, 23, 41, cedar[1])

    for y in range(14, 43):
        put_px(img, 21, y, cedar[3] if y < 23 else cedar[2])
        put_px(img, 22, y, cedar[0])

    # Oak bottom mug molding (y=41..43)
    vline(img, 3, 41, 42, cedar[0])
    for x in range(4, 21):
        c1 = cedar[4] if x < 12 else (cedar[3] if x < 17 else cedar[2])
        c2 = cedar[3] if x < 11 else (cedar[2] if x < 17 else cedar[1])
        put_px(img, x, 41, c1)
        put_px(img, x, 42, c2)
        put_px(img, x, 43, cedar[0])
    put_px(img, 21, 43, cedar[0])

    # Two chunky freestanding slotted oak stand feet with 3/4 top planes
    for fx in (4, 15):
        is_left = fx == 4
        hline(img, fx + 1, fx + 3, 40, cedar[0])
        vline(img, fx, 41, 44, cedar[0])
        vline(img, fx + 4, 41, 44, cedar[0])
        hline(img, fx, fx + 4, 45, cedar[0])
        # 3/4 upward-facing top plane of each wooden foot
        fill_rect(img, fx + 1, 41, fx + 3, 42, cedar[5] if is_left else cedar[4])
        put_px(img, fx + 1, 41, cedar[6] if is_left else cedar[5])
        # Front end-grain face of each foot
        hline(img, fx + 1, fx + 3, 43, cedar[4] if is_left else cedar[3])
        hline(img, fx + 1, fx + 3, 44, cedar[2] if is_left else cedar[1])

    # Thick oak handle on the right (x=22..29, y=15..35) with 3/4 top planes
    # Upper handle arm
    hline(img, 22, 27, 15, cedar[0])
    put_px(img, 28, 16, cedar[0])
    put_px(img, 28, 17, cedar[0])
    for x in range(22, 28):
        put_px(img, x, 16, cedar[6] if x < 25 else cedar[5])
        put_px(img, x, 17, cedar[5] if x < 26 else cedar[4])
        put_px(img, x, 18, cedar[4] if x < 26 else cedar[3])
        put_px(img, x, 19, cedar[3] if x < 26 else cedar[2])
    put_px(img, 28, 18, cedar[2])
    put_px(img, 28, 19, cedar[1])
    vline(img, 29, 18, 32, cedar[0])
    hline(img, 23, 25, 20, cedar[0])

    # Vertical thick outer handle grip (x=25..29, y=20..29)
    vline(img, 25, 21, 28, cedar[0])
    for y in range(20, 29):
        put_px(img, 26, y, cedar[5] if 21 <= y <= 25 else cedar[4])
        put_px(img, 27, y, cedar[3])
        put_px(img, 28, y, cedar[2] if y < 25 else cedar[1])

    # Lower handle arm with visible 3/4 inner top plane
    hline(img, 23, 25, 29, cedar[0])
    for x in range(22, 29):
        if x < 28:
            put_px(img, x, 30, cedar[5] if x < 25 else cedar[4])
            put_px(img, x, 31, cedar[4] if x < 26 else cedar[3])
            put_px(img, x, 32, cedar[3] if x < 26 else cedar[2])
            put_px(img, x, 33, cedar[2] if x < 26 else cedar[1])
            put_px(img, x, 34, cedar[1])
        else:
            put_px(img, 28, 30, cedar[2])
            put_px(img, 28, 31, cedar[1])
            put_px(img, 28, 32, cedar[1])
            put_px(img, 28, 33, cedar[0])
    put_px(img, 28, 34, cedar[0])
    hline(img, 22, 27, 35, cedar[0])

    # Dark mug blackboard front (kuro ramp, x=3..20, y=16..40)
    vline(img, 3, 16, 40, kuro[0])
    hline(img, 4, 20, 40, kuro[0])
    for y in range(16, 40):
        put_px(img, 4, y, kuro[3] if y < 37 else kuro[2])
        for x in range(5, 21):
            if x == 20:
                c = kuro[1]
            elif x + (y - 18) * 0.45 < 20.5:
                c = kuro[2]
            else:
                c = kuro[1]
            put_px(img, x, y, c)

    # Scalloped white foam cap (white ramp) with broad 3/4 top plane (y=2..12) and 4 front scallops
    y_top_map = {
        2: 8, 3: 5, 4: 4, 5: 3, 6: 2, 7: 2, 8: 3, 9: 3,
        10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 3,
        17: 3, 18: 2, 19: 2, 20: 3, 21: 4, 22: 5, 23: 7,
    }
    y_bot_map = {
        2: 14, 3: 16, 4: 17, 5: 17, 6: 16,
        7: 15,
        8: 17, 9: 18, 10: 18, 11: 17,
        12: 15,
        13: 17, 14: 17, 15: 17,
        16: 15,
        17: 17, 18: 18, 19: 18, 20: 17,
        21: 15, 22: 14, 23: 12,
    }

    # Overhang cast shadow onto dark blackboard front and 3/4 oak side
    for x in range(4, 21):
        put_px(img, x, y_bot_map[x] + 1, kuro[0])
    put_px(img, 21, y_bot_map[21] + 1, cedar[1])

    foam_mask = [[False] * 32 for _ in range(48)]
    for x in range(2, 24):
        for y in range(y_top_map[x], y_bot_map[x] + 1):
            foam_mask[y][x] = True

    def is_foam_outline(px_x: int, px_y: int) -> bool:
        for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
            if nx < 0 or nx >= 32 or ny < 0 or ny >= 48 or not foam_mask[ny][nx]:
                return True
        return False

    for x in range(2, 24):
        yb = y_bot_map[x]
        for y in range(y_top_map[x], yb + 1):
            if is_foam_outline(x, y):
                put_px(img, x, y, white[0])
                continue

            # 3/4 right-side foam wrap (x=21..22)
            if x >= 21:
                col = white[4] if y <= 9 else (white[2] if y <= 12 else white[1])
                put_px(img, x, y, col)
                continue

            # Broad 3/4 upward-facing top plane of the puffy foam cap (y <= 11)
            if y <= 11:
                if (x in (8, 9) and y in (5, 6)) or (x in (15, 16) and y in (6, 7)):
                    col = white[4]
                elif y >= 10:
                    col = white[6] if x <= 16 else white[5]
                elif x <= 15:
                    col = white[6]
                else:
                    col = white[5]
                put_px(img, x, y, col)
                continue

            # Front overhanging scallops (y = 12..yb-1)
            if x in (7, 12, 16) and y >= 13:
                col = white[2]
            elif y == yb - 1:
                col = white[2] if x < 14 else white[1]
            elif y == 12:
                col = white[5] if x < 16 else white[4]
            elif y <= 14:
                col = white[4] if (x % 5) in (3, 4, 0) and x < 18 else white[3]
            else:
                col = white[3] if x < 15 else white[2]
            put_px(img, x, y, col)

    # Single chalk drawing of a bread loaf centred on the dark front (x=6..18, y=26..33)
    loaf_map = {
        "B": white[6],
        "W": white[5],
        "m": white[3],
        "c": white[2],
        "d": kuro[6],
        "s": kuro[5],
        "/": kuro[1],
    }
    loaf_rows = [
        "...WBBBBWW...",
        ".WBcccccccWW.",
        "WBc/Bc/Bc/WdW",
        "Wc/cc/cc/cddm",
        "Wccccccddddsm",
        "Wddddddddsssm",
        ".mdssssssssm.",
        "..mWWWmmmmm..",
    ]
    for dy, row in enumerate(loaf_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, 6 + dx, 26 + dy, loaf_map[ch])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bard-foot-clapper", (32, 16), draw_bard_foot_clapper),
        ("fa-barrel-stave-fiddle-case", (32, 48), draw_barrel_stave_fiddle_case),
        ("fa-beer-foam-chalkboard", (32, 48), draw_beer_foam_chalkboard),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()