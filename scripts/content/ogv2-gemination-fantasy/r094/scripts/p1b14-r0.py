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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def make_layer(w, h):
    return [[None for _ in range(w)] for _ in range(h)]


def set_lpx(layer, x, y, col):
    h = len(layer)
    w = len(layer[0])
    if 0 <= x < w and 0 <= y < h:
        layer[y][x] = col


def outline_and_blit(img, layer, outline_col, skip_pred=None):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            col = layer[y][x]
            if col is None:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or layer[ny][nx] is None:
                    is_edge = True
                    break
            if is_edge and (skip_pred is None or not skip_pred(x, y)):
                px[x, y] = outline_col
            else:
                px[x, y] = col


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def draw_snowbound_rocking_cradle():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]

    # 1. Soft ground contact shadow (opaque dark ramp shades)
    for x in range(4, 45):
        if x < 17:
            y_base = 28
            put_px(img, x, y_base + 1, conc[0])
        else:
            t = (x - 17) / 28.0
            y_base = int(round(29 - 2.5 * (t ** 1.8)))
            put_px(img, x, y_base, pave[0])
            put_px(img, x, y_base + 1, conc[0])

    # 2. Background snow mound behind right side of cradle & left snow apron behind rocker
    bg_snow = make_layer(w, h)
    for x in range(4, 46):
        if x < 18:
            y_top = int(round(25.8 + 0.6 * math.sin(x * 0.5)))
            y_bot = 28
        else:
            t = (x - 18) / 27.0
            y_top = int(round(18.0 - 7.0 * math.sin(math.pi * (t ** 0.82)) + 0.7 * math.sin(x * 0.45)))
            y_bot = int(round(28.5 - 2.5 * (t ** 1.8)))
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy <= 2 and x < 39:
                col = wh[6] if (x + y) % 3 != 0 else cw[5]
            elif dy <= 5:
                col = cw[5] if x < 36 else cw[4]
            elif y >= y_bot - 1:
                col = cw[2]
            else:
                col = cw[4] if x < 34 else cw[3]
            set_lpx(bg_snow, x, y, col)
    outline_and_blit(img, bg_snow, cw[0])

    # Helper for high arched endboards tilted sideways into the drift
    def build_endboard(x_back, y_back, x_front, y_front, height, arch_h, lean_dx, inner_view):
        layer = make_layer(w, h)
        steps_t = 80
        steps_y = 60
        # 2px outer/right rim thickness first
        for it in range(steps_t + 1):
            t = it / steps_t
            yt_arch = (1 - t) * y_back + t * y_front - arch_h * math.sin(math.pi * t)
            yb_base = (1 - t) * (y_back + height) + t * (y_front + height)
            xb_base = (1 - t) * x_back + t * x_front
            for iy in range(steps_y + 1):
                fy = iy / steps_y
                yy = int(round(yt_arch + fy * (yb_base - yt_arch)))
                xx_main = xb_base + lean_dx * (1.0 - fy)
                for dx_rim in (1, 2):
                    xx = int(round(xx_main + dx_rim))
                    col = cedar[6] if fy < 0.16 else (cedar[5] if fy < 0.45 else cedar[3])
                    set_lpx(layer, xx, yy, col)

        # Broad face of endboard
        for it in range(steps_t + 1):
            t = it / steps_t
            yt_arch = (1 - t) * y_back + t * y_front - arch_h * math.sin(math.pi * t)
            yb_base = (1 - t) * (y_back + height) + t * (y_front + height)
            xb_base = (1 - t) * x_back + t * x_front
            for iy in range(steps_y + 1):
                fy = iy / steps_y
                yy = int(round(yt_arch + fy * (yb_base - yt_arch)))
                xx = int(round(xb_base + lean_dx * (1.0 - fy)))
                in_panel = (0.18 < t < 0.82) and (0.20 < fy < 0.82)
                if inner_view:
                    if fy < 0.12:
                        col = cedar[6]
                    elif in_panel:
                        if t < 0.28 or fy < 0.28:
                            col = cedar[2]
                        else:
                            col = cedar[3] if (xx % 3 == 0) else cedar[4]
                    else:
                        col = cedar[5] if fy < 0.5 else cedar[4]
                else:
                    if fy < 0.12 and t < 0.75:
                        col = cedar[6]
                    elif in_panel:
                        if t < 0.27 or fy < 0.27:
                            col = cedar[3]
                        elif t > 0.73 or fy > 0.74:
                            col = cedar[5]
                        else:
                            col = cedar[4] if (xx % 3 != 0) else cedar[3]
                    else:
                        col = cedar[5] if (t + fy < 0.95) else cedar[4]
                set_lpx(layer, xx, yy, col)
        return layer

    # 3. Right high endboard (footboard, partly nested in right snowdrift)
    right_board = build_endboard(
        x_back=29.0, y_back=5.0, x_front=36.0, y_front=10.5,
        height=10.5, arch_h=3.6, lean_dx=2.2, inner_view=True
    )
    outline_and_blit(img, right_board, cedar[0])

    # 4. Back wooden side rail of cradle
    back_rail = make_layer(w, h)
    for iu in range(90):
        u = iu / 89.0
        xb = 10.0 + 20.0 * u
        yb = 7.2 - 2.0 * u
        for dy in range(6):
            xx = int(round(xb - 0.2 * dy))
            yy = int(round(yb + dy))
            if dy == 1:
                col = cedar[6] if u < 0.65 else cedar[5]
            elif dy == 2:
                col = cedar[4] if (int(u * 12) % 2 == 0) else cedar[3]
            else:
                col = cedar[3] if u < 0.6 else cedar[2]
            set_lpx(back_rail, xx, yy, col)
    outline_and_blit(img, back_rail, cedar[0])

    # 5. Plump blue quilt inside the cradle bed
    quilt = make_layer(w, h)
    for iu in range(100):
        u = iu / 99.0
        for iv in range(80):
            v = iv / 79.0
            dome = 1.6 * math.sin(math.pi * v) + 0.6 * math.sin(math.pi * u)
            qx = int(round(10.5 + 20.5 * u + 6.8 * v))
            qy = int(round(9.4 - 2.0 * u + 7.2 * v - dome))

            # Quilted patchwork grid seams & 3D puff shading
            gu = (u * 4.0) % 1.0
            gv = (v * 3.0) % 1.0
            is_seam = (gu < 0.13) or (gv < 0.16)
            puff_light = (0.5 - gu) * 0.5 + (0.5 - gv) * 0.6 + (0.55 - u) * 0.45 + (0.55 - v) * 0.65

            if u < 0.11:
                # Folded top quilt cuff near headboard
                col = blue[5] if v < 0.62 else blue[4]
            elif v < 0.12 or u > 0.90:
                col = blue[2] if v < 0.5 else blue[1]
            elif is_seam:
                col = blue[2] if (u + v < 1.15) else blue[1]
            else:
                if puff_light > 0.36:
                    col = blue[5]
                elif puff_light > 0.02:
                    col = blue[4]
                elif puff_light > -0.32:
                    col = blue[3]
                else:
                    col = blue[2]
            set_lpx(quilt, qx, qy, col)
    outline_and_blit(img, quilt, blue[0])

    # 6. Dipped front wooden side rail (tilted sideways into the snow)
    front_rail = make_layer(w, h)
    for iu in range(95):
        u = iu / 94.0
        xf = 16.5 + 20.0 * u
        yf = 15.2 - 2.0 * u
        for dy in range(6):
            xx = int(round(xf - 0.3 * dy))
            yy = int(round(yf + dy))
            if dy == 1:
                col = cedar[6] if u < 0.55 else cedar[5]
            elif dy == 2:
                col = cedar[4]
            elif dy == 3:
                col = cedar[3] if (int(u * 10) % 2 == 0) else cedar[2]
            else:
                col = cedar[2]
            set_lpx(front_rail, xx, yy, col)
    outline_and_blit(img, front_rail, cedar[0])

    # 7. Foreground soft snowdrift burying the right rocker & lapping over dipped front rail
    fg_snow = make_layer(w, h)
    for x in range(15, 46):
        t = (x - 15) / 30.0
        if x < 23:
            s = (x - 15) / 8.0
            y_top = int(round(26.5 - 8.5 * (s ** 0.85)))
        elif x < 31:
            s = (x - 23) / 8.0
            y_top = int(round(18.0 - 2.2 * math.sin(math.pi * s) - 1.5 * s))
        else:
            s = (x - 31) / 14.0
            y_top = int(round(16.5 - 3.8 * math.sin(math.pi * (s ** 0.8)) + 3.2 * (s ** 2.2)))
        y_bot = int(round(28.6 - 2.4 * (t ** 1.8)))
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            ridge_d = abs(y - (21 - int(0.18 * (x - 20))))
            if dy <= 2 and x < 41:
                col = wh[6] if (dy == 1 or x < 34) else cw[5]
            elif ridge_d == 0 and 22 <= x <= 38:
                col = cw[3]
            elif y >= y_bot - 1:
                col = cw[1] if x > 32 else cw[2]
            elif y >= y_bot - 3:
                col = cw[3] if x < 34 else cw[2]
            else:
                col = cw[5] if (dy <= 4 and x < 36) else cw[4]
            set_lpx(fg_snow, x, y, col)

    # Small soft snow tuft perched on the dipped front rail
    for x in range(19, 25):
        for y in range(15, 18):
            if (x in (19, 24) and y == 15):
                continue
            set_lpx(fg_snow, x, y, wh[6] if y <= 16 else cw[4])

    outline_and_blit(
        img, fg_snow, cw[0],
        skip_pred=lambda x, y: (16 <= x <= 19 and 25 <= y <= 27)
    )

    # 8. Exposed curved wooden rocker & twin rocker struts on the left (above the drift)
    rocker = make_layer(w, h)
    # Two short wooden struts leaving an open arch window between board & curved runner
    for sx, sy0, sy1 in ((8, 15, 21), (9, 16, 22), (14, 19, 24), (15, 19, 24)):
        for yy in range(sy0, sy1 + 1):
            set_lpx(rocker, sx, yy, cedar[4] if sx in (8, 14) else cedar[3])

    # Sweeping curved crescent rocker blade from (2, 15) down to (12, 26) and up to (19, 21)
    for ix in range(200):
        rx_f = 2.0 + 17.2 * (ix / 199.0)
        u = (rx_f - 11.4) / 8.2
        ry_f = 24.4 + 0.35 * (rx_f - 11.4) - 5.8 * (u * u)
        # Upturned scroll curls at both ends
        if rx_f < 3.4:
            ry_f -= 0.7 * (3.4 - rx_f)
        elif rx_f > 18.0:
            ry_f -= 0.8 * (rx_f - 18.0)

        xx = int(round(rx_f))
        yt = int(round(ry_f))
        thick = 3 if (3.2 < rx_f < 18.0) else 2
        for dy in range(thick + 1):
            yy = yt + dy
            if dy == 1:
                col = cedar[6] if rx_f < 13.5 else cedar[5]
            elif dy == 2:
                col = cedar[4] if rx_f < 14.5 else cedar[3]
            else:
                col = cedar[3]
            set_lpx(rocker, xx, yy, col)

    # Scroll tip caps so horns read chunky and round
    for sx, sy in ((2, 15), (3, 15), (2, 16), (3, 16), (18, 20), (19, 20), (19, 21)):
        set_lpx(rocker, sx, sy, cedar[5])

    outline_and_blit(img, rocker, cedar[0])

    # 9. Foreground left high endboard (headboard)
    left_board = build_endboard(
        x_back=8.0, y_back=7.0, x_front=15.0, y_front=12.0,
        height=8.6, arch_h=3.8, lean_dx=2.2, inner_view=False
    )
    outline_and_blit(img, left_board, cedar[0])

    return img


def draw_frozen_tulip_watering_can():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    red = PAL["red"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]

    # 1. Contact shadow beneath round handle & tipped lower side
    for x in range(3, 13):
        yb = 24 if x < 10 else 23
        put_px(img, x, yb, pave[0])
        if 4 <= x <= 9:
            put_px(img, x, yb + 1, conc[0])

    # 2. Blue ice puddle on ground (3/4 foreshortened with thick glassy front edge)
    puddle_top = [[False for _ in range(w)] for _ in range(h)]
    pcx, pcy = 20.5, 24.6
    for y in range(19, 30):
        for x in range(10, 31):
            dx = (x - pcx) / 9.8
            dy = (y - pcy) / 3.9
            ang = math.atan2(dy, dx)
            rmod = 1.0 + 0.07 * math.cos(3.0 * ang + 0.5) + 0.05 * math.sin(2.0 * ang)
            if math.hypot(dx, dy) <= rmod:
                puddle_top[y][x] = True

    puddle_layer = make_layer(w, h)
    for y in range(19, 31):
        for x in range(10, 31):
            if puddle_top[y][x]:
                dist_imp = math.hypot((x - 24.2) / 1.4, (y - 24.2) / 0.85)
                glint = ((x + 2 * y) % 9 == 0) and (13 <= x <= 27) and (21 <= y <= 26)
                if glint:
                    col = wh[6] if x < 21 else cw[5]
                elif dist_imp < 2.2:
                    col = cw[5] if dist_imp < 1.2 else blue[5]
                elif 3.0 < dist_imp < 4.1:
                    col = blue[5]
                elif (x - pcx) + (y - pcy) * 1.8 < -2.2:
                    col = blue[5]
                elif (x - pcx) + (y - pcy) * 1.8 < 3.5:
                    col = blue[4]
                else:
                    col = blue[3]
                set_lpx(puddle_layer, x, y, col)
            elif y >= 1 and puddle_top[y - 1][x]:
                set_lpx(puddle_layer, x, y, blue[2])
            elif y >= 2 and puddle_top[y - 2][x]:
                set_lpx(puddle_layer, x, y, blue[1])

    outline_and_blit(img, puddle_layer, blue[0])

    # 3. Round handle resting on the ground (clear open circular loop)
    handle_layer = make_layer(w, h)
    hcx, hcy = 6.3, 17.6
    for y in range(11, 25):
        for x in range(1, 13):
            dist = math.hypot(x - hcx, y - hcy)
            if 2.35 <= dist <= 5.35:
                nx = (x - hcx) / max(dist, 0.1)
                ny = (y - hcy) / max(dist, 0.1)
                light = -0.7 * nx - 0.7 * ny
                if light > 0.45:
                    col = red[5]
                elif light > 0.05:
                    col = red[4]
                elif light > -0.4:
                    col = red[3]
                else:
                    col = red[2] if y < 22 else red[1]
                set_lpx(handle_layer, x, y, col)
    outline_and_blit(img, handle_layer, red[0])

    # 4. Tipped red tulip watering can body, spout neck, and flared tulip-bell rose
    can_layer = make_layer(w, h)
    ax, ay = 10.0, 8.2
    bx, by = 15.6, 14.4
    vx, vy = bx - ax, by - ay
    vlen = math.hypot(vx, vy)
    ux, uy = vx / vlen, vy / vlen
    px_n, py_n = uy, -ux  # points up-right toward top-lit ridge

    # Tulip-bellied cylindrical can body
    for y in range(2, 22):
        for x in range(5, 22):
            rx, ry = x - ax, y - ay
            t = (rx * ux + ry * uy) / vlen
            s = rx * px_n + ry * py_n
            if -0.12 <= t <= 1.15:
                t_clamped = max(0.0, min(1.0, t))
                rad = 4.9 + 0.75 * math.sin(math.pi * (t_clamped ** 0.85))
                # Elliptical end-caps in 3/4 view
                in_shape = False
                if 0.0 <= t <= 1.0 and abs(s) <= rad:
                    in_shape = True
                else:
                    cx_cap = ax if t < 0.0 else bx
                    cy_cap = ay if t < 0.0 else by
                    du = (x - cx_cap) * ux + (y - cy_cap) * uy
                    ds = (x - cx_cap) * px_n + (y - cy_cap) * py_n
                    r_cap = 4.9 if t < 0.0 else 4.9
                    if (du / 2.5) ** 2 + (ds / r_cap) ** 2 <= 1.0:
                        in_shape = True
                if in_shape:
                    sn = s / max(rad, 0.1)  # +1 is upper-right ridge, -1 is lower-left belly
                    band = abs(t - 0.68) < 0.07
                    if sn > 0.35 and sn < 0.75:
                        col = red[5]
                    elif sn >= 0.05:
                        col = red[5] if band else red[4]
                    elif sn >= -0.38:
                        col = red[4] if band else red[3]
                    elif sn >= -0.72:
                        col = red[2]
                    else:
                        col = red[1]
                    set_lpx(can_layer, x, y, col)

    # Spout neck & flared tulip-bell spout
    sx0, sy0 = 16.5, 11.8
    sx1, sy1 = 25.2, 12.6
    svx, svy = sx1 - sx0, sy1 - sy0
    slen = math.hypot(svx, svy)
    sux, suy = svx / slen, svy / slen
    spx, spy = suy, -sux  # points upward

    for y in range(7, 18):
        for x in range(15, 27):
            du = ((x - sx0) * sux + (y - sy0) * suy) / slen
            ds = (x - sx0) * spx + (y - sy0) * spy
            if -0.05 <= du <= 1.04:
                if du < 0.52:
                    half_h = 1.65
                else:
                    f = (du - 0.52) / 0.52
                    half_h = 1.65 + 2.55 * (f ** 1.35)
                if abs(ds) <= half_h:
                    sn = ds / max(half_h, 0.1)
                    is_lip = du > 0.86
                    if is_lip:
                        col = red[5] if sn > -0.1 else red[3]
                    elif sn > 0.32:
                        col = red[5]
                    elif sn > -0.15:
                        col = red[4]
                    elif sn > -0.58:
                        col = red[3] if du > 0.52 else red[2]
                    else:
                        col = red[1]
                    set_lpx(can_layer, x, y, col)

    outline_and_blit(img, can_layer, red[0])

    # 3/4 Top opening & curved half-hood on the tilted top face of the watering can
    for y in range(3, 14):
        for x in range(5, 16):
            du = (x - ax) * ux + (y - ay) * uy
            ds = (x - ax) * px_n + (y - ay) * py_n
            ell = (du / 2.35) ** 2 + (ds / 4.7) ** 2
            if ell <= 1.0:
                if ell >= 0.68:
                    put_px(img, x, y, red[5] if ds > -1.0 else red[4])
                else:
                    if ds > 0.2:
                        # Splash hood half
                        put_px(img, x, y, red[4] if ds < 2.2 else red[5])
                    elif abs(ds - 0.2) <= 0.55:
                        put_px(img, x, y, red[1])
                    else:
                        # Open fill hole with a glint of frozen ice inside
                        if -0.4 <= du <= 0.7 and -2.3 <= ds <= -1.0:
                            put_px(img, x, y, glass[6] if du < 0.1 else blue[4])
                        else:
                            put_px(img, x, y, red[0])

    # Welded collar shading where spout meets body
    for y in range(10, 14):
        if img.getpixel((17, y))[3] == 255 and img.getpixel((17, y)) != red[0]:
            put_px(img, 17, y, red[2] if y >= 12 else red[3])

    # 5. Thick frozen stream connecting flared spout directly into the blue ice puddle
    stream_layer = make_layer(w, h)
    for y in range(10, 26):
        t = (y - 11.0) / 13.5
        t_c = max(0.0, min(1.0, t))
        cx_s = 24.6 + 0.8 * math.sin(math.pi * t_c) - 0.4 * t_c
        if y <= 15:
            # Emerges full-width from the angled oval face of the flared spout
            hw = 2.5 - 0.35 * abs(y - 12.8)
            x_min = max(23.6, cx_s - hw)
        elif y < 22:
            hw = 2.25 + 0.15 * math.sin(y * 0.9)
            x_min = cx_s - hw
        else:
            # Widens cleanly into the frozen puddle base
            hw = 2.35 + 1.1 * ((y - 21) / 4.0)
            x_min = cx_s - hw
        x_max = cx_s + hw
        for x in range(int(math.floor(x_min)), int(math.ceil(x_max)) + 1):
            if x_min <= x <= x_max:
                rel = (x - cx_s) / max(hw, 0.5)
                if rel < -0.32:
                    col = wh[6] if (y % 3 != 0) else cw[5]
                elif rel < 0.12:
                    col = cw[5] if (y % 4 == 1) else glass[6]
                elif rel < 0.52:
                    col = blue[5] if y < 22 else blue[4]
                else:
                    col = blue[3]
                set_lpx(stream_layer, x, y, col)

    # Small frozen icicle drip under lower lip of flared spout
    set_lpx(stream_layer, 23, 16, cw[5])
    set_lpx(stream_layer, 23, 17, blue[4])

    outline_and_blit(
        img, stream_layer, blue[0],
        skip_pred=lambda x, y: (y >= 22) or (x <= 24 and 10 <= y <= 15)
    )

    # Crisp frozen splash ring blending stream seamlessly into the puddle
    for x, y, col in (
        (21, 24, blue[5]), (22, 25, cw[5]), (23, 25, wh[6]),
        (24, 25, cw[5]), (25, 25, blue[5]), (26, 25, blue[4]),
        (27, 24, blue[5]), (22, 23, blue[5]),
    ):
        put_px(img, x, y, col)

    return img


def draw_felt_tree_skirt():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    red = PAL["red"]
    wh = PAL["white"]
    pave = PAL["pavement"]

    cx, cy = 15.5, 13.4
    rx_scale, ry_scale = 13.5, 10.1
    n_scallops = 14
    delta = (2.0 * math.pi) / n_scallops
    theta_0 = math.radians(96.0)
    # Exact 2-scallop wide open wedge aligned cleanly to scallop cusps
    wedge_lo = theta_0 - 2.0 * delta
    wedge_hi = theta_0
    r_hole = 0.265

    def query_top(x, y):
        dx = (x - cx) / rx_scale
        dy = (y - cy) / ry_scale
        r = math.hypot(dx, dy)
        if r < r_hole:
            return None
        theta = math.atan2(dy, dx) % (2.0 * math.pi)
        if wedge_lo < theta < wedge_hi:
            return None
        rel = ((theta - theta_0) % delta) / delta
        u = 2.0 * rel - 1.0
        lobe = 1.0 - u * u
        r_outer = 0.87 + 0.13 * lobe
        if r > r_outer:
            return None
        r_scarlet = 0.64 + 0.055 * lobe
        mat = "scarlet" if r < r_scarlet else "white"
        return (mat, r, theta, lobe, dx, dy, r_scarlet)

    top_grid = [[query_top(x, y) for x in range(w)] for y in range(h)]
    owner = [[None for _ in range(w)] for _ in range(h)]
    shade = [[None for _ in range(w)] for _ in range(h)]

    # Pass 1: Top plane shading + 3D extruded vertical felt thickness walls
    for y in range(h):
        for x in range(w):
            info = top_grid[y][x]
            if info is not None:
                mat, r, theta, lobe, dx, dy, r_scarlet = info
                owner[y][x] = mat
                if mat == "scarlet":
                    fold = math.sin(5.0 * theta + 0.45)
                    light = -0.62 * dx - 0.72 * dy + 0.17 * fold
                    # Subtle stitched seam right next to white scalloped border
                    if abs(r - r_scarlet) < 0.048:
                        col = wh[4] if ((x + y) % 3 == 0) else red[2]
                    elif light > 0.46:
                        col = red[5]
                    elif light > 0.10:
                        col = red[4]
                    elif light > -0.32:
                        col = red[3]
                    else:
                        col = red[2]
                    shade[y][x] = col
                else:
                    light = -0.6 * dx - 0.75 * dy + 0.12 * lobe
                    if lobe < 0.14:
                        col = wh[4] if light > 0.0 else wh[3]
                    elif light > 0.25:
                        col = wh[6]
                    elif light > -0.22:
                        col = wh[5]
                    else:
                        col = wh[4]
                    shade[y][x] = col
            else:
                # Check vertical extrusion from top surface above (3/4 thickness)
                for d in (1, 2, 3):
                    if y - d >= 0 and top_grid[y - d][x] is not None:
                        p_mat, p_r, p_theta, p_lobe, p_dx, p_dy, _ = top_grid[y - d][x]
                        max_d = 2 if p_r < 0.36 else 3
                        if d <= max_d:
                            owner[y][x] = p_mat
                            if p_mat == "scarlet":
                                shade[y][x] = red[2] if (d == 1 and p_dx < 0.15) else red[1]
                            else:
                                if p_lobe < 0.18:
                                    shade[y][x] = wh[1]
                                elif d == 1:
                                    shade[y][x] = wh[3] if p_dx < 0.2 else wh[2]
                                else:
                                    shade[y][x] = wh[2] if p_dx < 0.0 else wh[1]
                        break

    # Pass 2: Material-specific darkest-shade outlines on all exterior/cut/hole edges
    px = img.load()
    for y in range(h):
        for x in range(w):
            mat = owner[y][x]
            if mat is None:
                continue
            ext_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or owner[ny][nx] is None:
                    ext_edge = True
                    break
            if ext_edge:
                px[x, y] = red[0] if mat == "scarlet" else wh[0]
            else:
                px[x, y] = shade[y][x]

    # Pass 3: Soft 1px contact shadow under thick front scalloped rim & cut wedge wall
    for y in range(15, h):
        for x in range(w):
            if owner[y][x] is None and y >= 1 and owner[y - 1][x] is not None:
                dx = (x - cx) / rx_scale
                dy = (y - 1 - cy) / ry_scale
                r = math.hypot(dx, dy)
                if y >= 21 or r >= 0.40:
                    px[x, y] = pave[0]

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
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-rocking-cradle", (48, 32), draw_snowbound_rocking_cradle()),
        ("fa-frozen-tulip-watering-can", (32, 32), draw_frozen_tulip_watering_can()),
        ("fa-felt-tree-skirt", (32, 32), draw_felt_tree_skirt()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()