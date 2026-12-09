import sys
import os
import math
import random
from pathlib import Path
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def put_grid(img, rows, cmap, ox=0, oy=0):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, ox + dx, oy + dy, cmap[ch])


def draw_frost_boulder():
    """16x16 wedge-shaped slate boulder with overhanging white snowcap above a steep blue-gray face."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Ramps: coolwhite & white for snowcap, tile & kawara for blue-gray slate, glass for ice contact shadow
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    kw = PAL["kawara"]
    gl = PAL["glass"]

    cmap = {
        # Snowcap (overhanging top plane + lip)
        "S": cw[0],  # snow dark outline (#5c6480)
        "s": cw[1],  # snow under-lip shadow (#8088a0)
        "m": cw[2],  # snow mid-shadow (#a4acbe)
        "c": cw[3],  # snow cool mid (#c4cad6)
        "w": cw[4],  # snow light (#dde2e8)
        "W": cw[5],  # snow bright (#eef2f2)
        "H": wh[6],  # pure peak highlight (#fcfaf4)
        # Slate boulder (steep exposed blue-gray wedge face)
        "B": tl[0],  # slate darkest outline (#1e2440)
        "d": tl[1],  # slate deep shadow (#2c3858)
        "f": tl[2],  # slate mid-dark face (#3e5070)
        "g": tl[3],  # slate mid blue-gray (#546a88)
        "l": tl[4],  # slate lit facet (#7088a0)
        "L": tl[5],  # slate bright ridge (#92a8b8)
        # Contact shadow on ice/snow ground
        "x": kw[1],  # deep ground contact (#2a2c4a)
        "y": gl[2],  # soft ice shadow (#224868)
    }

    # 16x16 strict 3/4 view:
    # Rows 1..7: broad overhanging snowcap (wedge slanting up-right to a peak, ~43% of height)
    # Rows 6..14: steep exposed blue-gray slate front & right dark wedge face with sharp cleavage ridge
    # Row 14..15: opaque ground contact shadow
    grid = [
        "......SSSSS.....",  # 0
        "...SSSWWWWWS....",  # 1
        "..SWWHWWWWwwS...",  # 2
        ".SWWHWWWWwwwcS..",  # 3
        ".SWWWWWWwwccmsS.",  # 4
        ".SwcwwwccmmssSS.",  # 5
        ".SSsccsSmssSSdB.",  # 6  <- overhanging snow lip + icicle/drip bumps
        "..BSssBggfBSddB.",  # 7  <- deep shadow right under snow overhang
        "..BllgLgggfdddB.",  # 8  <- steep slate face: lit left facet, sharp L ridge, shaded right facet
        "..BllggggffdddB.",  # 9
        "..BglgggfffddBB.",  # 10
        "..BggggfffdddB..",  # 11
        "..BgggfffddddB..",  # 12
        "..BBffffddddBxy.",  # 13
        "...yBBBBBBBBxxy.",  # 14 <- wedge base + contact shadow
        "....yyxxxxxyyy..",  # 15
    ]
    put_grid(img, grid, cmap)
    return img


def fill_ellipse_px(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                put_px(img, x, y, color)


def draw_ice_fishing_reel():
    """32x32 broad orange fishing reel upright in a low blue wooden cradle on ice, solid disk cheek, chunky crank, pale line across top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bl = PAL["blue"]
    tl = PAL["tile"]
    gl = PAL["glass"]
    orng = PAL["orange"]
    cr = PAL["cream"]
    st = PAL["steel"]
    wd = PAL["wood"]
    cw = PAL["coolwhite"]

    # 1. Contact shadow on the ice (opaque dark ice/blue tones)
    fill_ellipse_px(img, 16.0, 28.2, 12.5, 2.6, gl[1])
    fill_ellipse_px(img, 16.5, 28.0, 10.5, 1.9, gl[0])
    # Small ice gleam/snow flecks next to base skids for grounded winter feel
    for px, py in [(4, 28), (5, 29), (27, 29), (28, 28)]:
        put_px(img, px, py, cw[2])

    # 2. Back parts of the low blue wooden cradle (visible behind/left of the reel)
    # Left rear runner top plane & inner blue frame crosspiece
    draw.polygon([(4, 22), (10, 19), (23, 19), (17, 22)], fill=bl[3])
    draw.line([(4, 22), (10, 19), (23, 19)], fill=bl[0])

    # Rear upright post (supports far axle of the broad reel)
    draw.rectangle([8, 12, 11, 21], fill=bl[2], outline=bl[0])
    draw.line([(9, 13), (9, 20)], fill=bl[4])  # top-left light edge

    # 3. Broad upright cylindrical reel:
    # Back orange flange (left-top cheek peeking behind the wound spool)
    fill_ellipse_px(img, 12.0, 13.0, 6.2, 8.2, orng[0])
    fill_ellipse_px(img, 12.0, 13.0, 5.2, 7.2, orng[3])
    # Top-left bright rim highlight on back flange
    for y in range(6, 14):
        for x in range(7, 13):
            if img.getpixel((x, y)) == orng[3] and (x + y < 19):
                put_px(img, x, y, orng[4])
    put_px(img, 9, 6, orng[5])
    put_px(img, 10, 6, orng[5])

    # Broad spool barrel wound tightly with pale fishing line across the top & front!
    # Connects back cheek (cx=12) to front solid disk cheek (cx=18.5)
    for dx_i in range(0, 14):
        cx = 12.2 + dx_i * 0.45
        cy = 13.0 + dx_i * 0.12
        fill_ellipse_px(img, cx, cy, 4.9, 6.6, cr[0])

    for dx_i in range(1, 13):
        cx = 12.2 + dx_i * 0.45
        cy = 13.0 + dx_i * 0.12
        rx, ry = 4.1, 5.7
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        # Vertical strand grooves (alternatingdx_i gives wound-line texture across top!)
        strand_shift = (dx_i % 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    # 3/4 top-left lighting across cylindrical barrel
                    if ny < -0.45:
                        col = cr[6] if strand_shift == 0 else cr[5]
                    elif ny < -0.05:
                        col = cr[5] if strand_shift == 0 else cr[4]
                    elif ny < 0.35:
                        col = cr[3] if strand_shift == 0 else cr[2]
                    else:
                        col = cr[2] if strand_shift == 0 else cr[1]
                    put_px(img, x, y, col)

    # Trailing pale line dropping down from front-left of spool toward the ice hole
    for ly in range(15, 29):
        put_px(img, 10, ly, cr[5] if ly < 22 else cr[3])
        if ly % 3 == 0:
            put_px(img, 9, ly, cr[1])

    # 4. Solid orange disk cheek (front-right broad face of the upright reel)
    cx_f, cy_f = 19.0, 14.2
    rx_f, ry_f = 6.4, 8.4
    fill_ellipse_px(img, cx_f, cy_f, rx_f, ry_f, orng[0])
    # Shade solid disk cheek with rich 3/4 volume + machined concentric bevel ring
    for y in range(int(cy_f - ry_f - 1), int(cy_f + ry_f + 2)):
        for x in range(int(cx_f - rx_f - 1), int(cx_f + rx_f + 2)):
            nx = (x - cx_f) / (rx_f - 0.95)
            ny = (y - cy_f) / (ry_f - 0.95)
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                light = -0.6 * nx - 0.8 * ny
                # Outer rim bevel vs inner solid disk plate
                if r2 > 0.72:
                    if light > 0.35:
                        col = orng[5]
                    elif light > -0.1:
                        col = orng[4]
                    elif light > -0.45:
                        col = orng[3]
                    else:
                        col = orng[1]
                elif r2 > 0.56:
                    # Subtle recessed groove on solid disk cheek
                    col = orng[2] if light > 0 else orng[1]
                else:
                    if light > 0.4:
                        col = orng[4]
                    elif light > -0.15:
                        col = orng[3]
                    else:
                        col = orng[2]
                put_px(img, x, y, col)

    # 5. Low blue wooden cradle (front skid, front A-frame bracket, side timber joints)
    # Left/front-left base skid (3/4 top plane + front dark blue face)
    # Left skid bar running front-to-back
    draw.polygon([(3, 24), (9, 20), (12, 20), (6, 24)], fill=bl[4])   # skid top plane
    draw.polygon([(3, 24), (6, 24), (6, 27), (3, 27)], fill=bl[2])    # skid front end
    draw.rectangle([3, 24, 6, 27], outline=bl[0])
    draw.line([(3, 24), (9, 20), (12, 20)], fill=bl[0])
    draw.line([(4, 24), (9, 21)], fill=bl[5])  # crisp highlight on top edge

    # Cross-plank connecting left skid and right skid under the reel
    draw.polygon([(6, 23), (23, 23), (25, 21), (9, 21)], fill=bl[3])  # top plane of cradle bed
    draw.rectangle([6, 23, 23, 26], fill=bl[2], outline=bl[0])        # front face of cradle bed
    draw.line([(7, 22), (23, 22)], fill=bl[4])                        # plank top highlight
    draw.line([(7, 25), (22, 25)], fill=bl[1])                        # plank lower shadow

    # Right/front skid runner (supports the front cheek side of the cradle)
    draw.polygon([(19, 25), (25, 20), (28, 20), (23, 25)], fill=bl[4])  # top plane
    draw.polygon([(23, 25), (28, 20), (28, 23), (23, 28)], fill=bl[1])  # shaded right outer face
    draw.rectangle([19, 25, 23, 28], fill=bl[2], outline=bl[0])         # front end block
    draw.line([(19, 25), (25, 20), (28, 20), (28, 23), (23, 28)], fill=bl[0])
    draw.line([(20, 24), (25, 20)], fill=bl[5])

    # Front upright cradle post / wooden bracket rising to hold center axle
    draw.polygon([(17, 25), (17, 15), (21, 15), (22, 25)], fill=bl[2], outline=bl[0])
    draw.polygon([(17, 15), (19, 14), (22, 14), (21, 15)], fill=bl[4], outline=bl[0])  # post top bevel
    draw.line([(18, 16), (18, 24)], fill=bl[3])  # lit left edge of upright post
    draw.line([(20, 16), (21, 24)], fill=bl[1])  # shaded right edge

    # 6. Center steel hub + ONE chunky crank handle on the front disk cheek
    # Steel hub nut at (19, 15)
    draw.rectangle([18, 13, 21, 16], fill=st[3], outline=st[0])
    put_px(img, 19, 14, st[5])

    # Chunky crank arm angling down-right from hub (19,15) to (25,19)
    draw.polygon([(19, 14), (21, 13), (26, 18), (24, 20)], fill=st[4], outline=st[0])
    draw.line([(20, 14), (25, 18)], fill=st[5])  # bright top bevel on crank arm

    # Chunky wooden crank knob jutting out in 3/4 view at (24..29, 17..21)
    draw.rectangle([24, 17, 29, 21], fill=wd[3], outline=wd[0])
    draw.rectangle([25, 17, 28, 18], fill=wd[5])  # top plane of chunky handle
    put_px(img, 25, 17, wd[6])                    # specular wood highlight
    draw.line([(25, 20), (28, 20)], fill=wd[1])   # underside shadow of knob

    return img


def draw_thick_line(img, x0, y0, x1, y1, color, r=0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                put_px(img, x + dx, y + dy, color)


def draw_iceboat():
    """48x48 low wooden iceboat on three black runners, taut red triangular sail, open blue cockpit, wide crossbeam over front skates."""
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kr = PAL["kuro"]     # black iron runners / skates
    wd = PAL["wood"]     # hull side & mast dark wood
    cd = PAL["cedar"]    # warm wooden deck & crossbeam top planes
    bl = PAL["blue"]     # open blue cockpit lining & coaming
    rd = PAL["red"]      # taut red triangular sail
    aka = PAL["aka"]     # sail subtle cloth shading / seams
    gl = PAL["glass"]    # soft dark ice contact shadows
    cw = PAL["coolwhite"]

    # Orientation: 3/4 top-down diagonal pointing down-left (bow at (7,39), stern at (41,25))
    # Wide runner plank (crossbeam) crosses near front from upper-left skate (7,25) to lower-right skate (28,44)
    # Rear steering runner under stern at (41,27)
    # Tall mast steps at (18,33) rising to (18,3), carrying a huge taut red triangular sail!

    # 1. Soft opaque contact shadows under runners & hull on the ice
    # Shadow under crossbeam & hull
    draw.polygon([(7, 29), (28, 46), (31, 45), (10, 28)], fill=gl[1])
    draw.polygon([(8, 41), (42, 29), (44, 31), (11, 43)], fill=gl[1])
    # Darker core contact shadows directly beneath the 3 skates
    draw.polygon([(4, 29), (10, 27), (12, 28), (6, 30)], fill=gl[0])     # under upper-left front skate
    draw.polygon([(25, 45), (32, 43), (33, 44), (26, 46)], fill=gl[0])  # under lower-right front skate
    draw.polygon([(38, 29), (44, 27), (45, 28), (39, 30)], fill=gl[0])  # under rear stern skate
    # Crisp ice scratch lines trailing from the skates
    draw.line([(12, 27), (16, 25)], fill=cw[2])
    draw.line([(33, 43), (37, 41)], fill=cw[2])

    # 2. THREE BLACK RUNNERS (SKATES) - kuro ramp (kuro[0]..kuro[5])
    def draw_skate(bx, by):
        """Draws a low black iron iceboat skate aligned along the boat's heading (-2.4, +1.0)."""
        # Blade bottom edge from (bx-3, by+1) to (bx+4, by-2)
        pts_blade = [
            (bx - 4, by + 1),  # upturned front tip
            (bx - 2, by + 2),
            (bx + 4, by),
            (bx + 4, by - 2),
            (bx - 2, by),
        ]
        draw.polygon(pts_blade, fill=kr[2], outline=kr[0])
        # Steel runner bevel glint along bottom
        draw.line([(bx - 2, by + 1), (bx + 3, by - 1)], fill=kr[4])
        put_px(img, bx - 4, by + 1, kr[5])  # upturned toe glint
        # Black iron chock/mount bracket rising to crossbeam/hull
        draw.rectangle([bx - 1, by - 3, bx + 2, by], fill=kr[1], outline=kr[0])
        put_px(img, bx, by - 2, kr[3])

    # Upper-left front skate (port runner)
    draw_skate(8, 27)
    # Rear steering skate under stern
    draw_skate(41, 27)

    # 3. WIDE WOODEN CROSSBEAM (RUNNER PLANK) OVER FRONT SKATES
    # Spans cleanly from upper-left skate mount (6, 24) across hull (17, 34) to lower-right skate mount (29, 43)
    # Top plane (visible 3/4 width) + front/side thickness
    cb_top = [(6, 24), (9, 23), (31, 41), (27, 42)]
    cb_front_left = [(6, 24), (27, 42), (27, 44), (6, 26)]
    cb_front_end = [(27, 42), (31, 41), (31, 43), (27, 44)]

    draw.polygon(cb_front_left, fill=wd[3], outline=wd[0])
    draw.polygon(cb_front_end, fill=wd[2], outline=wd[0])
    draw.polygon(cb_top, fill=cd[4], outline=wd[0])
    # Wood plank highlight & taper shading along wide crossbeam
    draw.line([(8, 24), (29, 41)], fill=cd[5])
    draw.line([(7, 25), (27, 42)], fill=wd[2])
    # Iron strap bolts over front skate ends
    draw.rectangle([7, 23, 8, 25], fill=kr[2], outline=kr[0])

    # 4. LOW WOODEN HULL (3/4 top-down view from bow (5,39) to stern (42,24))
    # Hull points: sleek pointed bow at front-left, wider mid-body around open blue cockpit, tapered stern
    hull_top = [
        (5, 39),   # bow nose
        (13, 33),  # port shoulder
        (26, 27),  # port mid-aft
        (39, 23),  # port stern corner
        (43, 24),  # stern transom tip
        (32, 31),  # starboard aft
        (18, 38),  # starboard shoulder
    ]
    # Visible front-right / starboard hull side face (gives unmistakable 3/4 low wooden hull thickness)
    hull_side = [
        (5, 39),
        (18, 38),
        (32, 31),
        (43, 24),
        (43, 27),
        (32, 35),
        (18, 41),
        (5, 41),
    ]
    draw.polygon(hull_side, fill=wd[3], outline=wd[0])
    # Shade hull side: deeper shadow toward bottom & stern, warmer wood near bow
    draw.polygon([(18, 39), (32, 32), (42, 25), (42, 27), (32, 34), (18, 41)], fill=wd[2])
    draw.line([(6, 40), (17, 39)], fill=wd[4])
    draw.line([(18, 41), (32, 35), (43, 27)], fill=wd[0])

    # Draw wooden deck top plane
    draw.polygon(hull_top, fill=cd[4], outline=wd[0])
    # Deck planking lines & top-left sunlit bevel along port gunwale
    draw.line([(6, 38), (13, 33), (26, 27), (39, 23)], fill=cd[6])
    draw.line([(8, 38), (16, 34)], fill=cd[5])
    draw.line([(10, 39), (17, 37)], fill=cd[3])
    # Iron bowsprit nose cap
    draw.polygon([(4, 39), (7, 38), (7, 41), (4, 40)], fill=kr[2], outline=kr[0])
    put_px(img, 5, 39, kr[5])

    # Re-draw starboard half of crossbeam overlapping or locked cleanly into hull joint (classic under-or-over crossbeam strap)
    # In classic iceboats, the hull rests on or notches tightly over the wide crossbeam with iron U-straps;
    # let's draw the starboard crossbeam arm extending clearly out to the lower-right front skate!
    sb_top = [(19, 36), (22, 34), (31, 41), (27, 42)]
    sb_side = [(19, 36), (27, 42), (27, 44), (19, 38)]
    sb_end = [(27, 42), (31, 41), (31, 43), (27, 44)]
    # Lower-right front skate under the crossbeam tip!
    draw_skate(28, 44)
    draw.polygon(sb_side, fill=wd[3], outline=wd[0])
    draw.polygon(sb_end, fill=wd[1], outline=wd[0])
    draw.polygon(sb_top, fill=cd[4], outline=wd[0])
    draw.line([(21, 35), (29, 41)], fill=cd[5])
    draw.rectangle([28, 41, 29, 43], fill=kr[2], outline=kr[0])  # iron skate bolt

    # 5. OPEN BLUE COCKPIT (aft of the mast, clearly visible 3/4 open tub inside the wooden deck)
    cockpit_rim = [
        (21, 33),  # front-left cockpit coaming
        (33, 27),  # rear-left
        (38, 26),  # rear-right apex
        (36, 29),  # rear-right side
        (25, 35),  # front-right
    ]
    # Outer dark blue coaming outline
    draw.polygon(cockpit_rim, fill=bl[2], outline=bl[0])
    # Inner open blue cockpit interior: dark blue shadow under far-left wall, lit blue floor & seat on right
    cockpit_inner = [
        (22, 33),
        (33, 28),
        (36, 27),
        (35, 29),
        (25, 34),
    ]
    draw.polygon(cockpit_inner, fill=bl[3])
    # Far wall interior cast shadow (top-left inner wall drops down into cockpit)
    draw.line([(22, 33), (33, 28), (36, 27)], fill=bl[1])
    draw.line([(23, 33), (33, 29)], fill=bl[2])
    # Lit lower-right blue cockpit floor / padded blue seat plank
    draw.line([(25, 34), (34, 29)], fill=bl[4])
    draw.polygon([(32, 28), (36, 27), (35, 29), (33, 30)], fill=bl[4])  # blue rear backrest
    # Crisp light-blue highlight along top rim of blue cockpit coaming
    draw.line([(21, 32), (33, 26)], fill=bl[5])
    put_px(img, 25, 35, bl[5])
    put_px(img, 26, 35, bl[4])

    # 6. RIGGING STAYS (fore-stay & side shroud before sail so sail overlaps cleanly where needed)
    # Forestay from masthead/upper-mast (18, 6) down to bow tip (5, 39)
    draw.line([(5, 39), (17, 6)], fill=kr[3])
    # Port shroud from upper mast (17, 8) to upper-left crossbeam tip (7, 24)
    draw.line([(7, 24), (17, 8)], fill=kr[2])

    # 7. WOODEN BOOM & MAST + SINGLE TAUT RED TRIANGULAR SAIL
    # Mast rises vertically at x=17..18 from deck step (18, 34) up to masthead (18, 3)
    # Boom extends from mast gooseneck (19, 30) aft above the open blue cockpit to (44, 19)
    # Note: Keep boom high enough (y=30 -> y=19) so the open blue cockpit at y=26..35 remains 100% unobstructed and crystal clear!

    # Taut red triangular sail vertices:
    # Head (top): (19, 3)
    # Tack (front-bottom at mast): (19, 29)
    # Clew (aft-bottom at boom tip): (44, 19)
    hx, hy = 19, 3
    tx, ty = 19, 29
    cx_s, cy_s = 44, 19

    # Fill triangular sail polygon and shade with wind-filled taut curvature + panel seams
    min_x, max_x = 18, 45
    min_y, max_y = 3, 30

    def edge_fn(ax, ay, bx, by, px, py):
        return (px - ax) * (by - ay) - (py - ay) * (bx - ax)

    area = edge_fn(hx, hy, cx_s, cy_s, tx, ty)
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            w0 = edge_fn(cx_s, cy_s, tx, ty, x, y)
            w1 = edge_fn(tx, ty, hx, hy, x, y)
            w2 = edge_fn(hx, hy, cx_s, cy_s, x, y)
            if (w0 >= 0 and w1 >= 0 and w2 >= 0 and area > 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0 and area < 0):
                u = w0 / area  # weight toward head (top)
                v = w1 / area  # weight toward clew (aft)
                w = w2 / area  # weight toward tack (mast bottom)

                # Slight taut belly lighting: top-left near luff/upper-belly catches bright winter sun,
                # lower-aft toward foot/leech curves into deeper crimson
                belly = math.sin(math.pi * min(1.0, max(0.0, 1.0 - v))) * 0.15
                lum = 0.55 * u + 0.45 * w - 0.35 * v + belly

                if lum > 0.50:
                    col = rd[5]
                elif lum > 0.34:
                    col = rd[4]
                elif lum > 0.16:
                    col = rd[3]
                elif lum > -0.02:
                    col = rd[2]
                else:
                    col = rd[1]

                # Diagonal taut sail cloth panel seams (parallel to foot/boom)
                # Foot line equation: y + 0.4*x = const
                seam_val = (y + 0.4 * x)
                if abs(seam_val - 22.0) < 0.42 or abs(seam_val - 28.0) < 0.42 or abs(seam_val - 33.5) < 0.42:
                    # Shift one step darker for crisp sewn panel seam
                    if col == rd[5]:
                        col = rd[4]
                    elif col == rd[4]:
                        col = rd[3]
                    elif col == rd[3]:
                        col = rd[2]

                put_px(img, x, y, col)

    # Crisp dark-red outline around the taut red triangular sail (using red[0], never black)
    draw.line([(hx, hy), (cx_s, cy_s)], fill=rd[0])  # leech (upper-right diagonal edge)
    draw.line([(tx, ty), (cx_s, cy_s)], fill=rd[0])  # foot (above boom)
    draw.line([(hx, hy), (tx, ty)], fill=rd[0])      # luff (along mast)
    # Bright top-left sun highlight along upper luff curve
    draw.line([(20, 5), (20, 17)], fill=rd[5])
    draw.line([(21, 7), (21, 14)], fill=rd[5])

    # Wooden Mast (x=17..18, y=3..35) in front/left of luff
    draw.rectangle([17, 3, 18, 35], fill=wd[4], outline=wd[0])
    draw.line([(17, 4), (17, 34)], fill=cd[5])  # sunlit left edge of wooden mast
    draw.line([(18, 4), (18, 34)], fill=wd[2])  # shaded right edge of mast
    put_px(img, 17, 2, cd[6])                   # masthead finial cap
    put_px(img, 18, 2, wd[0])
    # Mast step collar on wooden deck
    draw.rectangle([16, 34, 19, 36], fill=wd[2], outline=wd[0])

    # Wooden Boom sparing aft from mast (18, 30) to clew (45, 19)
    draw.line([(18, 30), (45, 19)], fill=cd[5])
    draw.line([(18, 31), (45, 20)], fill=wd[1])
    put_px(img, 45, 19, wd[0])

    # Starboard shroud cable from upper mast (18, 9) down to front-right crossbeam skate (28, 41)
    # Drawn subtly over lower corner or behind boom for 3D depth, plus mainsheet from boom to stern!
    draw.line([(37, 23), (38, 26)], fill=cw[2])  # taut pale mainsheet rope down to aft deck block

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x},{y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-frost-boulder", (16, 16), draw_frost_boulder()),
        ("fa-winter-ice-fishing-reel", (32, 32), draw_ice_fishing_reel()),
        ("fa-winter-iceboat", (48, 48), draw_iceboat()),
    ]

    for sprite_id, size, img in sprites:
        verify_sprite(img, sprite_id, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()