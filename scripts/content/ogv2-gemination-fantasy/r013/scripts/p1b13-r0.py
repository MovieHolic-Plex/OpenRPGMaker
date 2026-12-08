import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode is {img.mode}, expected RGBA")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_buoy_cradle():
    """fa-harbor-buoy-cradle: 32x48 px
    Red conical channel buoy upright in a low oak cradle,
    white band around broad belly, two wedge blocks bracing its front.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    R = PAL["red"]
    W = PAL["white"]
    O = PAL["wood"]
    C = PAL["cedar"]
    S = PAL["steel"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the oak cradle
    fill_ellipse(img, 16, 44.5, 13.5, 2.5, SH[0])
    fill_ellipse(img, 16, 44.0, 11.5, 1.8, SH[1])

    # 2. Back oak cradle beam & rear side rails (3/4 top-down depth)
    # Left & right side skids extending back-to-front
    # Left skid: x=3..7, y=31..45
    for y in range(31, 45):
        for x in range(3, 8):
            if x == 3 or x == 7 or y == 31 or y == 44:
                put_px(img, x, y, O[0])
            elif y <= 35:  # Top plane of left skid
                put_px(img, x, y, O[5] if x == 4 else O[4])
            else:  # Front face of left skid
                put_px(img, x, y, O[3] if x <= 5 else O[2])

    # Right skid: x=24..28, y=31..45
    for y in range(31, 45):
        for x in range(24, 29):
            if x == 24 or x == 28 or y == 31 or y == 44:
                put_px(img, x, y, O[0])
            elif y <= 35:  # Top plane of right skid
                put_px(img, x, y, O[4] if x <= 26 else O[3])
            else:  # Front face of right skid (darker right side)
                put_px(img, x, y, O[2] if x <= 26 else O[1])

    # Rear oak crossbeam (partially visible behind buoy base)
    for y in range(30, 36):
        for x in range(6, 26):
            if y == 30 or y == 35:
                put_px(img, x, y, O[0])
            elif y <= 32:
                put_px(img, x, y, O[4])
            else:
                put_px(img, x, y, O[2])

    # 3. Buoy Lower Hull / Counterweight Bowl (sitting inside cradle, y=28..39)
    for y in range(28, 40):
        t = (y - 28) / 11.0
        rx = 10.5 * math.sqrt(max(0.15, 1.0 - 0.72 * t * t))
        x_min = int(round(15.5 - rx))
        x_max = int(round(15.5 + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - 15.5) / max(1.0, rx)
            if x == x_min or x == x_max or y == 39:
                col = R[0]
            else:
                if nx < -0.45:
                    col = R[3]
                elif nx < 0.0:
                    col = R[2]
                elif nx < 0.5:
                    col = R[1]
                else:
                    col = R[0]
            put_px(img, x, y, col)

    # 4. Buoy Main Conical Body + Broad Belly with White Band
    # Belly sits around y=22..29, tapering up as a cone to top deck at y=7..10
    for y in range(8, 31):
        if y <= 23:
            # Conical taper from top ring (rx=4.2 at y=8) to broad belly (rx=11.2 at y=23)
            t = (y - 8) / 15.0
            rx = 4.2 + t * 7.0
        else:
            # Broad rounded belly curving inward slightly from y=23 to y=30
            t = (y - 23) / 7.0
            rx = 11.2 - 1.4 * (t * t)

        x_min = int(round(15.5 - rx))
        x_max = int(round(15.5 + rx))

        for x in range(x_min, x_max + 1):
            nx = (x - 15.5) / max(1.0, rx)
            # Elliptical curvature drop across x for 3/4 cylindrical band wrap
            curve_y = y - 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
            is_white_band = 19.3 <= curve_y <= 24.6
            is_band_border = (18.6 <= curve_y < 19.3) or (24.6 < curve_y <= 25.3)

            if is_white_band:
                if x == x_min or x == x_max:
                    col = W[0]
                elif nx < -0.55:
                    col = W[4]
                elif nx < -0.15:
                    col = W[6]
                elif nx < 0.25:
                    col = W[5]
                elif nx < 0.60:
                    col = W[3]
                elif nx < 0.82:
                    col = W[2]
                else:
                    col = W[1]
            else:
                if x == x_min or x == x_max:
                    col = R[0]
                elif is_band_border:
                    # Crisp seam shadow/rivet lip bordering white band
                    col = R[1] if nx < 0.2 else R[0]
                else:
                    # Top-left light on conical red metal
                    if nx < -0.60:
                        col = R[3]
                    elif nx < -0.20:
                        col = R[5] if y < 18 else R[4]
                    elif nx < 0.18:
                        col = R[4] if y < 16 else R[3]
                    elif nx < 0.55:
                        col = R[2]
                    elif nx < 0.82:
                        col = R[1]
                    else:
                        col = R[0]
            put_px(img, x, y, col)

    # Rivets along the red steel seam & white band
    for rx_off in (-7, -3, 1, 5, 8):
        ry_band = int(round(22.0 + 2.1 * math.sqrt(max(0.0, 1.0 - (rx_off / 10.5) ** 2))))
        if 6 <= 16 + rx_off <= 25:
            put_px(img, 16 + rx_off, ry_band - 2, W[2] if rx_off < 2 else W[0])
            put_px(img, 16 + rx_off, ry_band - 5, R[5] if rx_off < 0 else R[1])

    # Number/stencil detail on white band front-left ("2")
    stencil = [
        (13, 22), (14, 22),
        (15, 23),
        (14, 24),
        (13, 25), (14, 25), (15, 25)
    ]
    for sx, sy in stencil:
        put_px(img, sx, sy, R[1])

    # 5. Top Plane of Conical Buoy (3/4 top-down visible circular cap + mooring ring/lantern cage)
    # Buoy flat top cap ellipse centered at (15.5, 8.2), rx=4.5, ry=2.4
    for y in range(5, 12):
        for x in range(10, 22):
            dx = (x - 15.5) / 4.6
            dy = (y - 8.2) / 2.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.72:
                    put_px(img, x, y, R[0])
                elif dx + dy < -0.2:
                    put_px(img, x, y, R[5])
                elif dx + dy < 0.35:
                    put_px(img, x, y, R[4])
                else:
                    put_px(img, x, y, R[3])

    # Steel mooring lug & top finial ring on top cap (y=2..8)
    # Base flange
    for x in range(13, 19):
        for y in range(6, 9):
            if x in (13, 18) or y == 8:
                put_px(img, x, y, S[0])
            else:
                put_px(img, x, y, S[4] if x <= 15 else S[2])
    # Top iron mooring ring
    ring_pts = [
        (14, 2, S[0]), (15, 2, S[0]), (16, 2, S[0]), (17, 2, S[0]),
        (13, 3, S[0]), (14, 3, S[5]), (15, 3, S[6]), (16, 3, S[4]), (17, 3, S[1]), (18, 3, S[0]),
        (13, 4, S[0]), (14, 4, S[4]), (17, 4, S[2]), (18, 4, S[0]),
        (13, 5, S[0]), (14, 5, S[3]), (15, 5, S[0]), (16, 5, S[0]), (17, 5, S[1]), (18, 5, S[0]),
        (14, 6, S[2]), (15, 6, S[4]), (16, 6, S[3]), (17, 6, S[1]),
    ]
    for px, py, pcol in ring_pts:
        put_px(img, px, py, pcol)

    # 6. Front Oak Cradle Crossbeam + Curved Saddle + Two Wedge Chock Blocks
    # Front oak crossbeam spanning x=2..29, y=36..44
    # Top plane of crossbeam: y=36..39 (dips slightly in center saddle)
    for x in range(2, 30):
        # Saddle dip in center x=9..22
        dip = 0
        if 9 <= x <= 22:
            dip = int(round(2.0 * math.sin(((x - 9) / 13.0) * math.pi)))
        y_top = 36 + dip
        y_mid = 39 + min(1, dip)
        y_bot = 44

        for y in range(y_top, y_bot + 1):
            if x == 2 or x == 29 or y == y_top or y == y_bot:
                put_px(img, x, y, O[0])
            elif y < y_mid:
                # Top plane of oak beam (bright oak grain)
                grain = O[6] if (x + y) % 5 == 0 else O[5]
                if x > 22:
                    grain = O[4]
                put_px(img, x, y, grain)
            elif y == y_mid:
                # Crisp front-top edge highlight
                put_px(img, x, y, O[5] if x < 20 else O[4])
            else:
                # Front vertical face of oak beam with horizontal wood grain
                if (y == 41 and x % 4 != 0) or (y == 42 and (x + 2) % 6 == 0):
                    col = O[2] if x < 21 else O[1]
                else:
                    col = O[3] if x < 21 else O[2]
                put_px(img, x, y, col)

    # End grain bolts on front crossbeam ends
    for bx in (4, 5, 26, 27):
        put_px(img, bx, 41, S[1])
        put_px(img, bx, 40, S[4])

    # Two distinct lighter oak/cedar wedge blocks bracing the buoy's front (left & right of belly center)
    # Left wedge block: x=6..12, y=32..40 (angled slope hugging buoy lower-left)
    for x in range(6, 13):
        # Slopes upward toward buoy center (rightward)
        slope_top = 35 - int((x - 6) * 0.55)
        face_top = 38 - int((x - 6) * 0.35)
        for y in range(slope_top, 41):
            if x == 6 or x == 12 or y == slope_top or y == 40:
                put_px(img, x, y, C[0])
            elif y < face_top:
                # Sloped top plane facing top-left light
                put_px(img, x, y, C[6] if x <= 9 else C[5])
            elif y == face_top:
                put_px(img, x, y, C[5])
            else:
                # Front vertical face of left wedge
                put_px(img, x, y, C[3] if x <= 9 else C[2])

    # Right wedge block: x=19..25, y=32..40 (angled slope hugging buoy lower-right)
    for x in range(19, 26):
        # Slopes upward toward buoy center (leftward)
        slope_top = 32 + int((x - 19) * 0.55)
        face_top = 36 + int((x - 19) * 0.35)
        for y in range(slope_top, 41):
            if x == 19 or x == 25 or y == slope_top or y == 40:
                put_px(img, x, y, C[0])
            elif y < face_top:
                # Sloped top plane facing top-right (slightly less bright than left wedge)
                put_px(img, x, y, C[5] if x <= 21 else C[4])
            elif y == face_top:
                put_px(img, x, y, C[4])
            else:
                # Front vertical face of right wedge
                put_px(img, x, y, C[2] if x <= 22 else C[1])

    return img


def draw_diving_helmet():
    """fa-harbor-diving-helmet: 32x32 px
    Domed copper diving helmet resting on its flared shoulder collar,
    broad blue front viewport crossed by brass bars, short side valve.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CP = PAL["orange"]   # Rich copper ramp
    CP_DARK = PAL["brick"][0]  # Deep warm dark copper outline
    BR = PAL["yellow"]   # Brass ramp for viewport bezel, cross-bars, bolts & valve
    BL = PAL["blue"]     # Blue glass viewport
    GL = PAL["glass"]    # Specular aqua/white-blue glint
    WH = PAL["coolwhite"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under flared shoulder collar
    fill_ellipse(img, 15.5, 27.5, 13.8, 3.8, SH[0])
    fill_ellipse(img, 15.5, 27.0, 12.2, 3.0, SH[1])

    # 2. Flared Copper Breastplate / Shoulder Collar (3/4 top-down oval bib, y=18..29, x=2..28)
    # Has front apron dipping to y=29, shoulder wings at x=2..28, y=21..26
    for y in range(18, 30):
        for x in range(2, 29):
            dx = (x - 15.0) / 13.0
            # Front apron bib extends slightly further down in center
            ry_eff = 5.4 + (1.2 if y > 23 else 0.0) * max(0.0, 1.0 - dx * dx * 1.6)
            dy = (y - 23.0) / ry_eff
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Thickness lip at outer edge
                dx_in = (x - 15.0) / 11.8
                dy_in = (y - 22.4) / (ry_eff - 1.1)
                d_in = dx_in * dx_in + dy_in * dy_in

                if d >= 0.84:
                    col = CP_DARK if (y > 23 or x > 18) else CP[0]
                elif d_in > 1.0 and y >= 23:
                    # Front vertical rim thickness of collar
                    col = CP[2] if x < 14 else (CP[1] if x < 21 else CP[0])
                else:
                    # Curved top plane of shoulder collar
                    light = -dx * 0.65 - dy * 0.55
                    if light > 0.42:
                        col = CP[4]
                    elif light > 0.10:
                        col = CP[3]
                    elif light > -0.25:
                        col = CP[2]
                    else:
                        col = CP[1]
                put_px(img, x, y, col)

    # Brass clamping straps & wing-bolts around the collar edge
    collar_studs = [
        (5, 23), (7, 25), (11, 27), (15, 27), (19, 27), (23, 25), (25, 23)
    ]
    for sx, sy in collar_studs:
        put_px(img, sx, sy, BR[4] if sx < 17 else BR[3])
        if sy + 1 < 29:
            put_px(img, sx, sy + 1, BR[1])

    # Brass neck ring Gasket (connecting dome to shoulder collar, centered at (15.0, 20.5))
    for y in range(17, 24):
        for x in range(7, 24):
            dx = (x - 15.0) / 8.0
            dy = (y - 20.5) / 3.0
            d = dx * dx + dy * dy
            if 0.58 <= d <= 1.0:
                if d >= 0.85 or y >= 23:
                    col = BR[0]
                elif dx < -0.25:
                    col = BR[4]
                elif dx < 0.35:
                    col = BR[3]
                else:
                    col = BR[1]
                put_px(img, x, y, col)

    # 3. Domed Copper Helmet Sphere/Cylinder (x=6..24, y=3..21)
    # In 3/4 top-down, the rounded top dome occupies y=3..11 clearly visible above front viewport y=10..20
    for y in range(3, 22):
        for x in range(6, 25):
            dx = (x - 15.0) / 9.2
            if y <= 13:
                dy = (y - 13.0) / 9.8
                inside = (dx * dx + dy * dy) <= 1.0
            else:
                # Cylindrical lower chamber sitting into neck ring
                dy = (y - 13.0) / 8.5
                inside = abs(dx) <= 1.0 and ((dx * dx * 0.82 + ((y - 16.5) / 5.2) ** 2) <= 1.15) and y <= 21

            if inside:
                # Check 1px outline boundary
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_p, ny_p = x + ox, y + oy
                    tdx = (nx_p - 15.0) / 9.2
                    if ny_p <= 13:
                        tdy = (ny_p - 13.0) / 9.8
                        n_in = (tdx * tdx + tdy * tdy) <= 1.0
                    else:
                        n_in = abs(tdx) <= 1.0 and ((tdx * tdx * 0.82 + ((ny_p - 16.5) / 5.2) ** 2) <= 1.15) and ny_p <= 21
                    if not n_in:
                        is_edge = True
                        break

                if is_edge:
                    put_px(img, x, y, CP_DARK if (x > 16 or y > 16) else CP[0])
                else:
                    # 3D spherical lighting from top-left (-0.55, -0.65, 0.52)
                    sx = (x - 15.0) / 9.0
                    sy = (y - 12.0) / 9.0
                    sz = math.sqrt(max(0.0, 1.0 - min(1.0, sx * sx + sy * sy)))
                    dot = -0.55 * sx - 0.62 * sy + 0.56 * sz

                    if dot > 0.78:
                        col = CP[5]
                    elif dot > 0.52:
                        col = CP[4]
                    elif dot > 0.20:
                        col = CP[3]
                    elif dot > -0.15:
                        col = CP[2]
                    else:
                        col = CP[1]
                    put_px(img, x, y, col)

    # Top crown brass lifting lug / air-vent boss on top plane of dome (y=4..6, x=14..16)
    put_px(img, 14, 4, BR[1])
    put_px(img, 15, 4, BR[4])
    put_px(img, 16, 4, BR[0])
    put_px(img, 14, 5, BR[5])
    put_px(img, 15, 5, BR[3])
    put_px(img, 16, 5, BR[1])

    # Small recessed side porthole hint on left temple (x=7..8, y=12..15) for extra 3D read
    put_px(img, 7, 12, BR[2])
    put_px(img, 7, 13, BL[3])
    put_px(img, 7, 14, BL[2])
    put_px(img, 7, 15, BR[1])
    put_px(img, 8, 13, BR[4])
    put_px(img, 8, 14, BR[3])

    # 4. Short Side Valve protruding on the right side of the helmet (x=23..29, y=13..18)
    # Brass threaded boss + short T-wheel / exhaust valve assembly
    # Valve neck: x=23..26, y=14..17
    for y in range(13, 19):
        for x in range(23, 29):
            # Collar flange at x=23..24, y=13..18
            if x in (23, 24):
                if y in (13, 18):
                    put_px(img, x, y, BR[0])
                elif y == 14:
                    put_px(img, x, y, BR[4])
                elif y in (15, 16):
                    put_px(img, x, y, BR[3])
                else:
                    put_px(img, x, y, BR[1])
            # Valve barrel x=25..26, y=14..17
            elif x in (25, 26) and 14 <= y <= 17:
                if y in (14, 17):
                    put_px(img, x, y, BR[0])
                elif y == 15:
                    put_px(img, x, y, BR[4])
                else:
                    put_px(img, x, y, BR[2])
            # Knurled valve cap / knob at x=27..28, y=13..18
            elif x in (27, 28):
                if x == 28 and y in (13, 18):
                    continue
                if x == 28 or y in (13, 18):
                    put_px(img, x, y, BR[0])
                elif y == 14:
                    put_px(img, x, y, BR[5])
                elif y == 15:
                    put_px(img, x, y, BR[3])
                else:
                    put_px(img, x, y, BR[1])

    # 5. Broad Blue Front Viewport Crossed by Brass Bars (centered at (15.0, 14.5), rx=5.6, ry=4.8)
    vp_cx, vp_cy = 15.0, 14.5
    vp_rx, vp_ry = 5.7, 4.9

    for y in range(9, 21):
        for x in range(9, 22):
            dx = (x - vp_cx) / vp_rx
            dy = (y - vp_cy) / vp_ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.78:
                    # Outer brass bezel outline
                    put_px(img, x, y, BR[0])
                elif d >= 0.53:
                    # Thick raised brass bezel frame
                    if dx + dy < -0.35:
                        col = BR[5]
                    elif dx + dy < 0.15:
                        col = BR[4]
                    elif dx + dy < 0.65:
                        col = BR[2]
                    else:
                        col = BR[1]
                    put_px(img, x, y, col)
                else:
                    # Deep ocean-blue glass interior
                    g_val = dx * 0.5 + dy * 0.5
                    if g_val < -0.28:
                        col = BL[4]
                    elif g_val < 0.05:
                        col = BL[3]
                    elif g_val < 0.35:
                        col = BL[2]
                    else:
                        col = BL[1]
                    put_px(img, x, y, col)

    # Specular glass reflection on upper-left quadrant of blue viewport (visible behind bars)
    put_px(img, 12, 12, WH[5])
    put_px(img, 13, 12, GL[5])
    put_px(img, 12, 13, GL[5])
    put_px(img, 17, 17, BL[4])

    # Brass protective grille bars crossing the viewport (vertical + horizontal cross-bars)
    # Vertical bar at x=15 (with dark side edge at x=16 inner shadow)
    for y in range(11, 19):
        put_px(img, 15, y, BR[4] if y <= 14 else BR[3])
        if 12 <= y <= 17 and (16, y) != (15, 14):
            # Subtle dark shadow on glass immediately right of vertical bar
            if img.getpixel((16, y)) in BL:
                put_px(img, 16, y, BL[0])

    # Horizontal bar at y=14..15 (y=14 bright brass bar, y=15 shadow/lower bevel)
    for x in range(11, 20):
        put_px(img, x, 14, BR[5] if x <= 14 else BR[3])
        if 12 <= x <= 18 and x != 15:
            if img.getpixel((x, 15)) in BL:
                put_px(img, x, 15, BL[0])

    # Center intersection boss of brass cross-bars
    put_px(img, 15, 14, BR[5])
    put_px(img, 14, 14, BR[4])
    put_px(img, 15, 15, BR[2])

    return img


def draw_diving_pump():
    """fa-harbor-diving-pump: 48x32 px
    Two upright brass pump cylinders share a red iron sled,
    with a black flywheel at one end and a thick yellow air hose curled across the front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    RD = PAL["red"]      # Red iron sled
    BR = PAL["yellow"]   # Brass upright pump cylinders
    HO = PAL["straw"]    # Thick yellow canvas/rubber air hose (distinct golden-yellow ramp + yellow highlights)
    YW = PAL["yellow"]
    FW = PAL["kuro"]     # Black cast-iron flywheel
    ST = PAL["steel"]    # Steel piston rods, crankshaft & fittings
    WD = PAL["wood"]     # Wooden crank handle grip
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under sled, flywheel, and front curled hose
    fill_rect(img, 4, 26, 43, 29, SH[0])
    fill_rect(img, 6, 25, 41, 28, SH[1])
    fill_ellipse(img, 9, 25, 6.5, 3.5, SH[0])
    fill_ellipse(img, 26, 28.5, 15.0, 2.5, SH[0])

    # 2. Rear A-frame stanchions / crankshaft standards (behind cylinders, x=15..39)
    for sx in (16, 36):
        for y in range(7, 21):
            put_px(img, sx, y, ST[0])
            put_px(img, sx + 1, y, ST[3] if sx == 16 else ST[2])
            put_px(img, sx + 2, y, ST[0])

    # 3. Red Iron Sled Base (3/4 top-down heavy Skid Frame, x=11..44, y=18..27)
    # Top deck plate of red iron sled: x=12..43, y=18..22
    for y in range(18, 23):
        for x in range(12, 44):
            if y == 18 or x == 12 or x == 43:
                put_px(img, x, y, RD[0])
            elif y == 19:
                put_px(img, x, y, RD[4] if x < 34 else RD[3])
            else:
                put_px(img, x, y, RD[3] if x < 35 else RD[2])

    # Front red iron sled runner with upturned ski-tips at ends (x=10..45, y=22..26)
    for y in range(22, 27):
        for x in range(10, 46):
            # Upturned sled runner noses on left (x=10..11) and right (x=44..45)
            if (x == 10 and y >= 25) or (x == 45 and y >= 25):
                continue
            if (x in (10, 11) and y == 21) or (x in (44, 45) and y == 21):
                put_px(img, x, y, RD[0])
                continue

            if y == 22:
                if x in (10, 45):
                    put_px(img, x, y, RD[0])
                else:
                    put_px(img, x, y, RD[5] if x < 32 else RD[4])
            elif y == 26 or x in (10, 45):
                put_px(img, x, y, RD[0])
            elif y == 23:
                put_px(img, x, y, RD[3] if x < 35 else RD[2])
            else:
                # Cutout lightening slots under sled beam to read unmistakably as a sled runner
                if y == 25 and (17 <= x <= 21 or 31 <= x <= 36):
                    put_px(img, x, y, RD[0])
                else:
                    put_px(img, x, y, RD[2] if x < 35 else RD[1])

    # Curved upturned right sled horn detail (x=44..46, y=20..24)
    put_px(img, 45, 20, RD[0])
    put_px(img, 46, 20, RD[0])
    put_px(img, 45, 21, RD[4])
    put_px(img, 46, 21, RD[0])
    put_px(img, 45, 22, RD[2])
    put_px(img, 46, 22, RD[0])

    # Bolt heads along red sled frame
    for bx in (14, 26, 39, 42):
        put_px(img, bx, 23, RD[5])
        put_px(img, bx, 24, RD[1])

    # 4. Two Upright Brass Pump Cylinders sharing the red iron sled
    # Cylinder 1 (left): cx=21.5 (x=18..25), y=9..21
    # Cylinder 2 (right): cx=31.5 (x=28..35), y=9..21
    def draw_brass_cylinder(x0, y_piston_offset):
        # Piston rod rising out of top gland up to crankshaft at y=5
        fill_rect(img, x0 + 3, 5, x0 + 4, 10, ST[1])
        for ry in range(5, 10):
            put_px(img, x0 + 2, ry, ST[0])
            put_px(img, x0 + 3, ry, ST[5])
            put_px(img, x0 + 4, ry, ST[3])
            put_px(img, x0 + 5, ry, ST[0])

        # Base mounting flange on red sled deck (y=19..21)
        for fx in range(x0 - 1, x0 + 9):
            put_px(img, fx, 19, BR[0] if fx in (x0 - 1, x0 + 8) else BR[4])
            put_px(img, fx, 20, BR[0] if fx in (x0 - 1, x0 + 8) else (BR[3] if fx < x0 + 4 else BR[1]))
            put_px(img, fx, 21, BR[0])

        # Upright cylindrical brass barrel (x0..x0+7, y=10..19)
        barrel_shades = [BR[0], BR[3], BR[5], BR[4], BR[3], BR[2], BR[1], BR[0]]
        for cy in range(10, 20):
            for i in range(8):
                col = barrel_shades[i]
                # Center reinforcing brass collar ring at y=15
                if cy == 15 and 0 < i < 7:
                    col = BR[5] if i <= 3 else BR[2]
                elif cy == 16 and 0 < i < 7:
                    col = BR[1] if i >= 4 else BR[2]
                put_px(img, x0 + i, cy, col)

        # 3/4 Top Plane of Brass Cylinder Cap + Stuffing Gland (y=8..11)
        for tx in range(x0, x0 + 8):
            if tx in (x0, x0 + 7):
                put_px(img, tx, 9, BR[0])
                put_px(img, tx, 10, BR[0])
            else:
                put_px(img, tx, 8, BR[0])
                put_px(img, tx, 9, BR[5] if tx <= x0 + 4 else BR[4])
                put_px(img, tx, 10, BR[4] if tx <= x0 + 3 else BR[3])
                put_px(img, tx, 11, BR[1])

        # Stuffing-box gland nut around piston rod on top plane
        put_px(img, x0 + 3, 8, BR[5])
        put_px(img, x0 + 4, 8, BR[3])
        put_px(img, x0 + 2, 8, BR[0])
        put_px(img, x0 + 5, 8, BR[0])

    draw_brass_cylinder(18, 0)
    draw_brass_cylinder(28, 2)

    # Brass manifold pipe linking the two cylinders near base (x=25..28, y=17..19) + pressure gauge
    for px in range(25, 29):
        put_px(img, px, 17, BR[0])
        put_px(img, px, 18, BR[4])
        put_px(img, px, 19, BR[1])

    # Small round pressure gauge between cylinders at (26..27, 13..15)
    fill_rect(img, 25, 12, 28, 15, BR[0])
    put_px(img, 26, 13, PAL["white"][6])
    put_px(img, 27, 13, PAL["red"][3])
    put_px(img, 26, 14, PAL["white"][4])
    put_px(img, 27, 14, PAL["white"][5])

    # Top Horizontal Crankshaft & Connecting Journals linking flywheel to both pistons (x=9..39, y=4..6)
    for x in range(9, 39):
        # Crank throws offset up/down over each cylinder
        y_bar = 5
        if 20 <= x <= 23:
            y_bar = 4
        elif 30 <= x <= 33:
            y_bar = 6
        put_px(img, x, y_bar - 1, ST[0])
        put_px(img, x, y_bar, ST[5])
        put_px(img, x, y_bar + 1, ST[2])
        put_px(img, x, y_bar + 2, ST[0])

    # Right end brass bearing cap on stanchion (x=37..39, y=5..7)
    fill_rect(img, 37, 5, 39, 7, BR[0])
    put_px(img, 38, 5, BR[5])
    put_px(img, 38, 6, BR[3])

    # 5. Black Cast-Iron Flywheel at the Left End (3/4 foreshortened vertical wheel: x=2..15, y=3..25)
    # Drawn as a foreshortened 3D wheel (rx=5.8, ry=10.5, centered at (8.8, 14.0)) with rim depth + spokes
    fw_cx, fw_cy = 9.0, 14.0
    fw_rx, fw_ry = 5.6, 10.4

    # First draw back/right rim thickness offset by +2px in x for 3D wheel depth
    for y in range(3, 26):
        for x in range(3, 17):
            dx = (x - (fw_cx + 1.6)) / fw_rx
            dy = (y - fw_cy) / fw_ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.72 <= d <= 1.0:
                if d >= 0.87:
                    put_px(img, x, y, FW[0])
                else:
                    put_px(img, x, y, FW[1])

    # Flywheel spokes (4 curved/angled cast-iron spokes radiating from hub (9, 14))
    spoke_Targets = [(6, 6), (12, 7), (6, 22), (12, 21), (4, 14), (13, 14)]
    draw = ImageDraw.Draw(img)
    for tx, ty in spoke_Targets:
        draw.line([(9, 14), (tx, ty)], fill=FW[0], width=3)
    for tx, ty in spoke_Targets:
        draw.line([(9, 14), (tx, ty)], fill=FW[3], width=1)

    # Front face of black cast-iron flywheel rim
    for y in range(3, 26):
        for x in range(2, 16):
            dx = (x - fw_cx) / fw_rx
            dy = (y - fw_cy) / fw_ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.70 <= d <= 1.0:
                if d >= 0.88 or d <= 0.75:
                    put_px(img, x, y, FW[0])
                else:
                    # Top-left metallic sheen on black iron wheel rim
                    ang_light = -dx * 0.65 - dy * 0.65
                    if ang_light > 0.45:
                        col = FW[5]
                    elif ang_light > 0.10:
                        col = FW[3]
                    elif ang_light > -0.25:
                        col = FW[2]
                    else:
                        col = FW[1]
                    put_px(img, x, y, col)

    # Flywheel central hub & wooden crank handle protruding outward-left (x=2..11, y=12..16)
    fill_ellipse(img, 9.0, 14.0, 2.4, 2.8, FW[0])
    fill_ellipse(img, 8.8, 13.8, 1.5, 1.8, ST[4])
    put_px(img, 8, 13, ST[6])

    # Wooden crank handle grip sticking out left at (x=1..6, y=15..17)
    for hx in range(1, 7):
        put_px(img, hx, 15, WD[0])
        put_px(img, hx, 16, WD[5] if hx <= 4 else WD[4])
        put_px(img, hx, 17, WD[2])
        put_px(img, hx, 18, WD[0])
    put_px(img, 1, 16, WD[0])
    put_px(img, 1, 17, WD[0])

    # 6. Thick Yellow Air Hose Curled Across the Front (y=21..30, x=13..45)
    # Exits brass outlet fitting on right cylinder front (x=34, y=21), sweeps right to x=43,
    # curls across the entire front foreground (y=26..29) to x=14, and loops into a neat front coil!
    def stamp_hose_disc(cx, cy, r_outer=2.2):
        # Two-pass stamp not needed if we draw tube centerline cleanly; instead we build a mask first!
        pass

    hose_points = []
    # Segment A: From right brass outlet (34, 21) curving out right and around to front-right (42, 26)
    seg_a = [
        (34.0, 21.0), (36.5, 21.5), (39.0, 22.2), (41.2, 23.3),
        (42.5, 24.8), (42.2, 26.3), (40.5, 27.4), (38.0, 28.0)
    ]
    # Segment B: Long thick foreground sweep across the front of the sled from right to left
    seg_b = [
        (35.5, 28.4), (32.5, 28.7), (29.5, 28.8), (26.5, 28.7),
        (23.5, 28.5), (20.5, 28.3), (17.8, 27.8), (15.5, 26.9),
        (14.2, 25.6), (14.6, 24.2), (16.5, 23.4), (19.2, 23.3),
        (22.0, 23.8), (24.5, 24.6), (26.8, 25.4), (29.0, 25.8)
    ]

    def render_hose_segment(pts, radius=2.15):
        # Rasterize dense centerline samples into a local distance/normal buffer for crisp 1px dark yellow outline
        samples = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1
            for s in range(steps + 1):
                t = s / steps
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

        mask = {}
        for y in range(18, 32):
            for x in range(11, 47):
                best_d = 999.0
                best_dy = 0.0
                best_dx = 0.0
                for sx, sy in samples:
                    dx = x - sx
                    dy = y - sy
                    d = math.sqrt(dx * dx + dy * dy)
                    if d < best_d:
                        best_d = d
                        best_dx = dx
                        best_dy = dy
                if best_d <= radius:
                    mask[(x, y)] = (best_d, best_dx, best_dy)

        for (x, y), (d, dx, dy) in mask.items():
            # Boundary check for crisp 1px outline in yellow[0] (#4a3020)
            is_border = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + ox, y + oy) not in mask:
                    is_border = True
                    break
            if is_border or d >= radius - 0.55:
                put_px(img, x, y, YW[0])
            else:
                # Cylindrical tube shading + ribbed hose texture every 3px
                rib = ((x + y) % 3 == 0)
                light = -dy * 0.78 - dx * 0.25
                if light > 0.45:
                    col = YW[5] if not rib else YW[4]
                elif light > -0.10:
                    col = YW[4] if not rib else YW[3]
                elif light > -0.65:
                    col = YW[3] if not rib else YW[2]
                else:
                    col = YW[1]
                put_px(img, x, y, col)

    # Render back loop first, then front sweeping loop overlapping cleanly in 3D!
    render_hose_segment(seg_b[8:], radius=1.95)
    render_hose_segment(seg_a + seg_b[:10], radius=2.15)

    # Brass outlet coupling at cylinder base (x=33..35, y=20..22) & brass nozzle coupling at hose end (x=29..31, y=25..26)
    fill_rect(img, 33, 20, 35, 22, ST[0])
    put_px(img, 34, 20, ST[5])
    put_px(img, 34, 21, ST[3])

    # Brass threaded hose nozzle tip resting at (29..32, 24..26)
    fill_rect(img, 29, 24, 32, 26, ST[0])
    put_px(img, 30, 25, ST[6])
    put_px(img, 31, 25, ST[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-buoy-cradle": (draw_buoy_cradle(), (32, 48)),
        "fa-harbor-diving-helmet": (draw_diving_helmet(), (32, 32)),
        "fa-harbor-diving-pump": (draw_diving_pump(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()