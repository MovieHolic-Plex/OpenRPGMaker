import sys
import os
import math
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink":["#1a1226","#2b203f","#3d2f52"],
    "concrete":["#3a3452","#544c68","#706a80","#908a94","#b0aaa6","#cdc8ba","#e6e2d0"],
    "pavement":["#2a2640","#403a56","#5a546c","#767084","#948e98","#b2aca8","#cec8bc"],
    "asphalt":["#1c1a2c","#2a2838","#3a3848","#4c4a5a","#615f6e","#787684"],
    "steel":["#1c1c2c","#30303f","#484a58","#646874","#848a92","#a8aeb0","#cdd2d0"],
    "tile":["#1e2440","#2c3858","#3e5070","#546a88","#7088a0","#92a8b8","#b8c8d0"],
    "glass":["#0e1630","#162a4a","#224868","#346a86","#5490a8","#86b8c8","#c4e0e4"],
    "white":["#6e6a84","#9490a4","#b4b0be","#d0ccd4","#e4e0e2","#f2eeea","#fcfaf4"],
    "coolwhite":["#5c6480","#8088a0","#a4acbe","#c4cad6","#dde2e8","#eef2f2"],
    "cream":["#5e4f5c","#857466","#ab9a78","#cdbd92","#e4d6a8","#f2e8c4","#faf3dc"],
    "kinari":["#6e5a6a","#94808a","#b8a49e","#d6c4b4","#ecd6c6","#f6ead8"],
    "stone":["#2b203f","#4a3a52","#6d6363","#928484","#aa9a94","#c4b8ac","#dcd4c4"],
    "flagstone":["#2a2a30","#44443e","#605f52","#7e7c68","#9c9a82","#bab8a0"],
    "wood":["#1e1420","#33202a","#4a2e2c","#633f2e","#7e5536","#9b6f44","#b88c5c"],
    "cedar":["#3b2634","#5a3b38","#7a543e","#9a7048","#b88e5c","#d2ac78","#e6c898"],
    "darkwood":["#140c14","#22141c","#331e22","#462a28","#5c3a30","#744e3c"],
    "floorwood":["#3c1e24","#5c3020","#804818","#a4662c","#c48a48","#dcb070"],
    "rooftile":["#2b203f","#562945","#7a3440","#a04a38","#c67832","#e0a04c","#ecdb95"],
    "brick":["#2e1830","#4a2236","#6b2c2b","#893437","#a8503e","#c47452","#dc9c74"],
    "soil":["#2a1a24","#44282a","#604034","#7e5c44","#9c7a5a","#b89a78"],
    "straw":["#3c3020","#5f5230","#857644","#aa9c5c","#cabe7c","#e4dca4"],
    "foliage":["#0e2024","#163428","#204c2c","#2f6a36","#4b8c3c","#73b83e","#a4d468"],
    "moss":["#232a1c","#3a4526","#566432","#768644","#98a85e","#bcc884"],
    "red":["#3a1030","#641a30","#8e2a30","#b84434","#d86a44","#ee9a6a"],
    "orange":["#4a2028","#783420","#a85420","#d07a2c","#e8a448","#f6cc7c"],
    "yellow":["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"],
    "green":["#0e2a2c","#164838","#247048","#3c9858","#68bc74","#a0dca0"],
    "blue":["#101a40","#1c3068","#2c4c90","#4470b0","#6c98cc","#a0c0e0"],
    "navy":["#0e1030","#181c4c","#262e6c","#3a468c","#5a68a8","#8690c4"],
    "teal":["#0c2a34","#144a50","#20706c","#3c9888","#6cbca0","#a4dcc0"],
    "pink":["#3c1c38","#6a3050","#984c6a","#c47088","#e09aa8","#f4c8cc"],
    "maple":["#2c1024","#4c1428","#701c2c","#942c30","#b44c3c","#d07850"],
    "lawn":["#163428","#2f6a36","#3d7b39","#4b8c3c","#5c9c3d","#73b83e"],
    "earth":["#604034","#7e5c44","#8d6b4f","#9c7a5a","#a98866","#b89a78"],
    "tarmac":["#2a2838","#3a3848","#434151","#4c4a5a","#565464","#615f6e"],
    "lane":["#6f6a7c","#7c7786","#85808d","#8d8894","#969199","#a09ba1"],
    "kawara":["#1b1a33","#2a2c4a","#3b4263","#51597c","#6a7592","#8a94a8","#adb3ba","#d2d2cc"],
    "ibushi":["#1f1c2e","#302e42","#464558","#5f5f70","#7c7d88","#9c9ca0","#bdbcb6","#dcd9cc"],
    "kuro":["#14121f","#201e30","#2f2e42","#414257","#575a6c","#727685","#949aa2","#b9bdbc"],
    "cha":["#24142a","#3d1f30","#5a2e33","#77423a","#95593f","#b47a4c","#d0a068","#e8c890"],
    "midori":["#12222c","#1c3638","#2a4e48","#3d6a5a","#588868","#7ea67e","#a8c49a","#d0dcb8"],
    "aka":["#2b1430","#4a1c34","#6e2a36","#8e3c38","#ac5640","#c87850","#e0a070","#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}

def validate_and_save(img, path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y}) in {path}")
    img.save(path, "PNG")

def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col

def draw_line(px, w, h, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(px, w, h, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy

def make_cradleboard():
    """
    fa-dune-palm-cradleboard (32x48):
    A flat wooden baby carrier board lying on the ground at a diagonal 3/4 angle
    (not upright like a figure!), propped slightly on a low kickstand at the head end.
    Head end (top-left) has a broad arched woven palm-leaf sun hood clearly open in 3/4 view.
    Lower 2/3 of the flat wooden board holds a folded ochre blanket strapped securely
    across the board with two broad blue woven straps/cords. Clearly an empty object lying down.
    """
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    blue = PAL["blue"]
    soil = PAL["soil"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on the ground beneath the angled flat board & kickstand
    # Lying diagonally from upper-left (head propped slightly) to lower-right (foot resting on ground)
    draw.polygon([(4, 21), (18, 17), (30, 39), (26, 45), (13, 45), (3, 27)], fill=pavement[1])
    draw.polygon([(5, 22), (17, 18), (29, 39), (25, 44), (14, 44), (4, 26)], fill=pavement[0])

    # Small wooden kickstand visible under the upper-left side of the board
    # Left prop leg
    draw_line(px, W, H, 5, 19, 3, 25, wood[0])
    draw_line(px, W, H, 6, 19, 4, 25, wood[3])
    draw_line(px, W, H, 7, 19, 5, 25, wood[1])
    # Crossbar under kickstand
    draw_line(px, W, H, 4, 24, 10, 23, wood[2])
    draw_line(px, W, H, 4, 25, 10, 24, wood[0])

    # 2. Flat tapering wooden carrier board lying diagonally (head at top-left, tapering foot at bottom-right)
    # Top face corners:
    # Head-left: (3, 16), Head-right: (19, 10)
    # Foot-right: (29, 36), Foot-left: (16, 42)
    # Thickness (front-left and front-bottom rim: 3-4 px thickness for 3/4 depth)
    top_poly = [(3, 16), (19, 10), (29, 36), (16, 42)]
    side_left_poly = [(3, 16), (16, 42), (16, 45), (3, 19)]
    side_front_poly = [(16, 42), (29, 36), (29, 39), (16, 45)]

    # Draw board side faces (3/4 front/side depth)
    draw.polygon(side_left_poly, fill=wood[3])
    draw.polygon(side_front_poly, fill=wood[2])

    # Draw board top plane
    draw.polygon(top_poly, fill=wood[5])

    # Wood plank grain & shading on top plane (top-left lighter, right/bottom slightly darker)
    for y in range(10, 43):
        for x in range(3, 30):
            if px[x, y] == wood[5]:
                # Longitudinal plank lines along vector (10, 26) -> roughly dx / dy ~ 0.42
                u = (x - 3) - (y - 16) * 0.5
                v = (y - 16) + (x - 3) * 0.35
                if int(round(u)) in (4, 9, 13):
                    px[x, y] = wood[4]
                elif u < 4 and v < 18:
                    px[x, y] = wood[6]
                elif u > 11 or v > 26:
                    px[x, y] = wood[4]

    # Notches / peg holes along board rails & wood outline
    draw_line(px, W, H, 3, 16, 19, 10, wood[0])
    draw_line(px, W, H, 19, 10, 29, 36, wood[0])
    draw_line(px, W, H, 3, 16, 16, 42, wood[6])   # Highlighted inner top-left bevel
    draw_line(px, W, H, 16, 42, 29, 36, wood[4])  # Front top bevel
    # Outer silhouette outlines of board thickness in wood[0]
    draw_line(px, W, H, 3, 16, 3, 19, wood[0])
    draw_line(px, W, H, 3, 19, 16, 45, wood[0])
    draw_line(px, W, H, 16, 45, 29, 39, wood[0])
    draw_line(px, W, H, 29, 36, 29, 39, wood[0])
    draw_line(px, W, H, 16, 42, 16, 45, wood[1])

    # Decorative carved wooden handle hole / header bar near top of board
    draw_line(px, W, H, 8, 15, 15, 12, wood[1])

    # 3. Small cream/kinari head pillow pad tucked inside the upper end of the board (visible under arch)
    kinari = PAL["kinari"]
    pillow_poly = [(7, 17), (16, 13), (18, 18), (9, 22)]
    draw.polygon(pillow_poly, fill=kinari[3])
    draw_line(px, W, H, 7, 17, 16, 13, kinari[0])
    draw_line(px, W, H, 8, 17, 15, 14, kinari[4])
    draw_line(px, W, H, 9, 22, 18, 18, kinari[1])

    # 4. Folded ochre / golden-orange blanket resting flat on the lower 2/3 of the board
    # Rectangular folded textile parcel with clear 3/4 top plane and thick folded side edges (no human shape!)
    bl_top = [(10, 21), (20, 17), (26, 33), (16, 38)]
    bl_left = [(10, 21), (16, 38), (16, 40), (10, 23)]
    bl_front = [(16, 38), (26, 33), (26, 35), (16, 40)]

    draw.polygon(bl_left, fill=orange[2])
    draw.polygon(bl_front, fill=orange[1])
    draw.polygon(bl_top, fill=yellow[3])

    # Blanket woven texture, layered fold crease, and top-left highlight
    for y in range(17, 39):
        for x in range(10, 27):
            if px[x, y] == yellow[3]:
                if (x + y) % 4 == 0:
                    px[x, y] = yellow[4]
                elif x > 21 or y > 33:
                    px[x, y] = orange[3]
                elif x < 15 and y < 26:
                    px[x, y] = yellow[4]

    # Folded turn-back cuff at top edge of blanket (shows clearly it's a flat folded blanket)
    cuff_poly = [(10, 21), (20, 17), (21, 20), (11, 24)]
    draw.polygon(cuff_poly, fill=yellow[4])
    draw_line(px, W, H, 11, 21, 19, 18, yellow[5])
    draw_line(px, W, H, 11, 24, 21, 20, orange[2])

    # Blanket dark outline (yellow[0] / orange[0])
    draw_line(px, W, H, 10, 21, 20, 17, orange[0])
    draw_line(px, W, H, 20, 17, 26, 33, orange[0])
    draw_line(px, W, H, 10, 21, 10, 23, orange[0])
    draw_line(px, W, H, 10, 23, 16, 40, orange[0])
    draw_line(px, W, H, 16, 40, 26, 35, orange[0])
    draw_line(px, W, H, 26, 33, 26, 35, orange[0])
    # Visible layered fold line on front edge of folded blanket
    draw_line(px, W, H, 17, 39, 25, 35, yellow[2])

    # 5. Two broad blue woven front straps / cords tied securely across the blanket and board rails
    # Strap 1 (upper-middle across blanket)
    # Goes from left board rail (10, 26)-(11, 29) across blanket top to right board rail (23, 21)-(24, 24)
    s1_poly = [(9, 26), (22, 20), (23, 23), (10, 29)]
    draw.polygon(s1_poly, fill=blue[3])
    draw_line(px, W, H, 9, 26, 22, 20, blue[0])
    draw_line(px, W, H, 10, 27, 21, 22, blue[4])  # Strap highlight
    draw_line(px, W, H, 13, 26, 17, 24, blue[5])  # Specular top-left glint
    draw_line(px, W, H, 10, 29, 23, 23, blue[0])
    # Wrap down left side of board
    draw_line(px, W, H, 8, 27, 8, 30, blue[0])
    draw_line(px, W, H, 9, 27, 9, 31, blue[2])
    draw_line(px, W, H, 10, 29, 10, 32, blue[1])

    # Strap 2 (lower-middle across blanket)
    s2_poly = [(12, 33), (25, 27), (26, 30), (13, 36)]
    draw.polygon(s2_poly, fill=blue[3])
    draw_line(px, W, H, 12, 33, 25, 27, blue[0])
    draw_line(px, W, H, 13, 34, 24, 29, blue[4])
    draw_line(px, W, H, 15, 33, 19, 31, blue[5])
    draw_line(px, W, H, 13, 36, 26, 30, blue[0])
    # Wrap down left side of board
    draw_line(px, W, H, 11, 34, 11, 37, blue[0])
    draw_line(px, W, H, 12, 34, 12, 38, blue[2])
    draw_line(px, W, H, 13, 36, 13, 39, blue[1])

    # Criss-cross cord knot detail in middle of straps
    put(px, W, H, 16, 25, blue[1])
    put(px, W, H, 19, 32, blue[1])

    # 6. Woven palm-leaf sun hood arching over the top/head end of the board (y=2..21, x=3..22)
    # Drawn as an open half-barrel / ribs canopy arching from left rail (4,17)-(7,22) over to right rail (18,11)-(21,16).
    # Because we see the sprite in 3/4 view from below-right/front, we see BOTH the wide woven exterior roof
    # of the arch AND the dark shaded interior underside opening facing down-right along the board,
    # avoiding any "hooded head/face" look!

    # First draw dark interior underside of the wicker arch (showing hollow open arch over pillow)
    under_arch = [
        (5, 18), (6, 12), (10, 9), (15, 8), (19, 11),
        (17, 14), (13, 13), (9, 15), (7, 20)
    ]
    draw.polygon(under_arch, fill=straw[1])
    # Rib shadows inside arch
    draw_line(px, W, H, 7, 15, 15, 11, straw[0])
    draw_line(px, W, H, 6, 13, 13, 10, straw[2])

    # Now draw the broad woven palm-fiber exterior canopy band arching over the head end
    # Front rib arch goes from left rail (7, 21) up over peak (11, 6)-(16, 5) down to right rail (21, 15)
    # Back rib arch goes from left head corner (3, 16) up over peak (7, 3)-(13, 2) down to right head corner (19, 10)
    hood_outer = [
        (3, 16), (4, 9), (7, 4), (12, 2), (16, 3), (19, 6), (21, 14),
        (19, 15), (17, 9), (13, 7), (9, 9), (7, 14), (7, 21), (5, 20)
    ]
    draw.polygon(hood_outer, fill=straw[3])

    # Add curved woven palm ribs and cross-hatch wicker texture across the canopy dome
    for y in range(2, 22):
        for x in range(3, 22):
            c = px[x, y]
            if c == straw[3]:
                # Distance along arch and across hood depth
                # Top-left dome receives bright sun
                d_top = (x - 9) * 0.6 + (y - 5) * 1.1
                weave = (x + y) % 2 == 0
                rib = (x - y // 2) % 3 == 0
                if d_top < 2:
                    px[x, y] = straw[5] if weave else straw[4]
                elif d_top < 6:
                    px[x, y] = straw[4] if weave else straw[3]
                elif d_top < 10:
                    px[x, y] = straw[3] if not rib else straw[2]
                else:
                    px[x, y] = straw[2] if weave else straw[1]

    # Distinct curved structural wicker rim hoops (back hoop, middle rib, front hoop)
    front_rim = [(7, 21), (7, 15), (9, 10), (13, 7), (17, 8), (20, 12), (21, 15)]
    back_rim = [(3, 16), (4, 9), (7, 4), (12, 2), (16, 3), (19, 6), (20, 10)]
    mid_rib = [(5, 18), (5, 12), (8, 7), (12, 4), (16, 5), (19, 9), (20, 13)]

    for i in range(len(back_rim) - 1):
        draw_line(px, W, H, back_rim[i][0], back_rim[i][1], back_rim[i+1][0], back_rim[i+1][1], straw[0])
    for i in range(len(mid_rib) - 1):
        draw_line(px, W, H, mid_rib[i][0], mid_rib[i][1], mid_rib[i+1][0], mid_rib[i+1][1], straw[2])
    for i in range(len(front_rim) - 1):
        # Bright sunlit inner rim edge with dark outline underneath
        draw_line(px, W, H, front_rim[i][0], front_rim[i][1], front_rim[i+1][0], front_rim[i+1][1], straw[4])
        draw_line(px, W, H, front_rim[i][0], front_rim[i][1]+1, front_rim[i+1][0], front_rim[i+1][1]+1, straw[0])

    # Highlight crown of the palm-fiber hood
    put(px, W, H, 9, 4, straw[5])
    put(px, W, H, 10, 4, straw[5])
    put(px, W, H, 11, 3, straw[5])
    put(px, W, H, 12, 3, straw[5])
    put(px, W, H, 8, 5, straw[5])

    # Clean outer silhouette of hood attachments to wooden rails
    draw_line(px, W, H, 3, 16, 7, 21, straw[0])
    put(px, W, H, 6, 20, blue[2])  # Blue cord lashing hood base to left rail
    put(px, W, H, 7, 20, blue[3])
    put(px, W, H, 20, 14, blue[2]) # Blue cord lashing hood base to right rail
    put(px, W, H, 21, 14, blue[1])

    return img


def draw_slipper(px, W, H, cx, cy, toe_dir=-1):
    """
    Draws one distinct indigo leather slipper lying flat inside the basket in 3/4 view.
    Each slipper has:
    - A tan/leather inner footbed opening at the heel/back end (clearly showing it is hollow footwear, NOT a claw/finger!)
    - A rounded indigo leather vamp covering the midfoot with golden-tan embroidery trim at the throat
    - A neat pointed upturned babouche toe curling slightly up at the front tip.
    """
    navy = PAL["navy"]
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]

    # Slipper oriented vertically/slightly angled from back-right heel (top) toward front-left pointed toe (bottom-left)
    # Total size ~ 6px wide x 15px long so 4 slippers (2 neat pairs) read super clearly side-by-side!
    # Heel / open footbed top: (cx+1, cy-6) to (cx+4, cy-1)
    # Vamp / enclosed front leather body: (cx-1, cy-1) to (cx+3, cy+5)
    # Upturned pointed toe tip rising at front: (cx-2, cy+4) to (cx, cy+7)

    # 1. Outer sole / dark indigo outline base
    for dy in range(-6, 6):
        for dx in range(-1, 5):
            # Taper at heel and front
            if dy == -6 and (dx < 1 or dx > 3):
                continue
            if dy == -5 and dx < 0:
                continue
            if dy >= 3 and (dx < 0 or dx > 3):
                continue
            if dy == 5 and (dx < 0 or dx > 2):
                continue
            put(px, W, H, cx + dx, cy + dy, navy[0])

    # 2. Hollow tan leather footbed opening at the heel half (dy from -5 to -1)
    # This warm tan insole opening immediately makes every item read unmistakably as a shoe/slipper!
    for dy in range(-5, 0):
        for dx in range(0, 4):
            if dy == -5 and (dx == 0 or dx == 3):
                continue
            col = cedar[3] if dx >= 2 else cedar[4]
            if dy == -5:
                col = cedar[1]  # Inner heel shadow under collar
            elif dy == -4 and dx == 1:
                col = cedar[2]
            put(px, W, H, cx + dx, cy + dy, col)

    # Thin indigo heel rim around the back of the footbed
    put(px, W, H, cx + 1, cy - 6, navy[2])
    put(px, W, H, cx + 2, cy - 6, navy[2])
    put(px, W, H, cx + 3, cy - 6, navy[1])
    put(px, W, H, cx + 0, cy - 5, navy[3])
    put(px, W, H, cx + 4, cy - 5, navy[1])

    # 3. Indigo leather vamp (front half covering instep/toes, dy from -1 to +5)
    for dy in range(0, 5):
        for dx in range(0, 4):
            if dy == 4 and dx == 3:
                continue
            # Rounded 3D shading across the leather vamp (bright top-left, deep navy right)
            if dx == 0:
                col = blue[3] if dy < 3 else blue[4]
            elif dx == 1:
                col = blue[4] if dy in (1, 2) else blue[3]
            elif dx == 2:
                col = navy[3]
            else:
                col = navy[1]
            put(px, W, H, cx + dx, cy + dy, col)

    # Golden/ochre stitched collar trim right across the vamp throat (dy = -1 / 0)
    put(px, W, H, cx + 0, cy - 1, yellow[3])
    put(px, W, H, cx + 1, cy + 0, yellow[4])
    put(px, W, H, cx + 2, cy + 0, yellow[3])
    put(px, W, H, cx + 3, cy - 1, yellow[2])

    # 4. Strongly upturned pointed babouche toe curling upward & slightly left at front tip
    # Rises cleanly above the front rim with a crisp specular highlight on the upturned tip
    # Base curve of toe
    put(px, W, H, cx - 1, cy + 3, navy[0])
    put(px, W, H, cx - 1, cy + 4, blue[3])
    put(px, W, H, cx + 0, cy + 5, blue[4])
    put(px, W, H, cx + 1, cy + 5, navy[2])
    put(px, W, H, cx + 2, cy + 5, navy[0])
    # Upturned tip curling up-left (shifted up in screen space: y+3, y+2 at x-2)
    put(px, W, H, cx - 2, cy + 3, blue[5])  # Bright upturned leather point tip!
    put(px, W, H, cx - 2, cy + 2, blue[4])  # Curled point apex
    put(px, W, H, cx - 3, cy + 2, navy[0])  # Outline left of tip
    put(px, W, H, cx - 2, cy + 1, navy[0])  # Outline top of tip
    put(px, W, H, cx - 1, cy + 2, navy[0])  # Inner curl outline
    put(px, W, H, cx - 2, cy + 4, navy[0])  # Under-toe shadow outline
    put(px, W, H, cx - 1, cy + 5, navy[0])
    put(px, W, H, cx + 0, cy + 6, navy[0])
    put(px, W, H, cx + 1, cy + 6, navy[0])

    # Visible tan leather sole edge underneath the upturned toe arch
    put(px, W, H, cx - 1, cy + 5, wood[4])
    put(px, W, H, cx + 0, cy + 6, wood[3])


def make_slipper_basket():
    """
    fa-indigo-slipper-basket (32x32):
    A round shallow woven tan basket seen in 3/4 top-down view (wide elliptical open top
    clearly visible ~65% of height + textured woven front basket wall ~35% below front lip),
    holding two neat pairs (4 slippers) of indigo leather babouche slippers lying flat side by side,
    each with a distinct tan footbed opening at the heel and pointed upturned toes rising neatly
    at the front lip. Completely avoids reading as claws or hands.
    """
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    pavement = PAL["pavement"]

    cx_b, cy_top = 16.0, 14.5
    rx, ry = 14.0, 9.5

    # 1. Soft contact shadow on ground beneath the round basket base (y = 18..30)
    for y in range(18, 31):
        for x in range(2, 31):
            dx = (x - 16.5) / 13.5
            dy = (y - 23.5) / 6.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                px[x, y] = pavement[0] if d < 0.78 else pavement[1]

    # 2. Basket exterior front wall (3/4 front face below the top ellipse, tapering slightly to base)
    # Top ellipse center (16, 14.5), rx=14, ry=9.5
    # Bottom base ellipse center (16, 21.0), rx=11.8, ry=7.8
    for y in range(14, 29):
        for x in range(1, 31):
            # Interpolate between rim y=14.5 and base y=21.0
            t = max(0.0, min(1.0, (y - 14.5) / 6.5))
            cur_rx = 14.0 * (1.0 - t) + 12.0 * t
            cur_ry = 9.5 * (1.0 - t) + 7.8 * t
            cur_cy = 14.5 * (1.0 - t) + 21.0 * t
            dx = (x - cx_b) / cur_rx
            dy = (y - cur_cy) / cur_ry
            d = dx * dx + dy * dy
            if y >= cur_cy - 1.0 and d <= 1.0:
                # Check if near outer bottom edge for dark outline
                dx_out = (x - cx_b) / (cur_rx - 1.0)
                dy_out = (y - cur_cy) / (cur_ry - 1.0)
                if dx_out * dx_out + dy_out * dy_out > 1.0 and y >= 16:
                    px[x, y] = straw[0]
                else:
                    # Coiled / woven wicker horizontal & vertical basket weave shading
                    # Light from top-left -> left side brighter, right/bottom darker
                    coil = (y % 2 == 0)
                    stitch = ((x + (y // 2)) % 3 == 0)
                    if x < 10:
                        col = straw[4] if (coil and not stitch) else straw[3]
                    elif x < 20:
                        col = straw[3] if (coil and not stitch) else straw[2]
                    else:
                        col = straw[2] if (coil and not stitch) else straw[1]
                    if y > 25:
                        col = straw[1] if col != straw[1] else straw[0]
                    px[x, y] = col

    # 3. Basket open interior cavity (top plane seen from 3/4 above)
    for y in range(4, 25):
        for x in range(1, 31):
            dx = (x - cx_b) / rx
            dy = (y - cy_top) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                dx_in = (x - cx_b) / (rx - 1.8)
                dy_in = (y - cy_top) / (ry - 1.6)
                d_in = dx_in * dx_in + dy_in * dy_in
                if d_in > 1.0:
                    # Braided rim band around the entire basket mouth
                    dx_edge = (x - cx_b) / (rx - 0.85)
                    dy_edge = (y - cy_top) / (ry - 0.85)
                    if dx_edge * dx_edge + dy_edge * dy_edge > 1.0:
                        px[x, y] = straw[0]  # Outer outline of rim
                    else:
                        # Braided straw rope highlight (brightest on top-left & front-left lip)
                        braid = ((x + y) % 2 == 0)
                        if x + y < 28:
                            px[x, y] = straw[5] if braid else straw[4]
                        elif x < 21:
                            px[x, y] = straw[4] if braid else straw[3]
                        else:
                            px[x, y] = straw[3] if braid else straw[2]
                else:
                    # Inside basket floor & back inner wall
                    # Inner back wall shadow directly under the upper-left back rim
                    dx_floor = (x - cx_b) / (rx - 1.8)
                    dy_floor = (y - (cy_top + 1.6)) / (ry - 1.8)
                    if dy < -0.35 and (dx_floor * dx_floor + dy_floor * dy_floor > 0.85 or y < 9):
                        # Inner vertical wall visible at back of shallow basket
                        px[x, y] = straw[1] if ((x + y) % 2 == 0) else cedar[2]
                    else:
                        # Flat woven basket floor
                        weave = ((x + y) % 2 == 0)
                        if x > 19 or y > 18:
                            px[x, y] = cedar[3] if weave else straw[2]
                        else:
                            px[x, y] = straw[3] if weave else cedar[4]

    # Inner rim shadow line separating braided rim from interior cavity
    for x in range(4, 29):
        for y in range(6, 12):
            dx_in = (x - cx_b) / (rx - 1.8)
            dy_in = (y - cy_top) / (ry - 1.6)
            if 0.88 <= dx_in * dx_in + dy_in * dy_in <= 1.05 and y < 13:
                px[x, y] = straw[0]

    # 4. Draw 2 neat pairs (4 slippers total) lying flat side-by-side inside the basket!
    # Paired neatly left-to-right with slight stagger following the round basket curve:
    # Pair 1 (left pair): x=7, x=12
    # Pair 2 (right pair): x=18, x=23
    # Having 4 side-by-side slippers grouped as 2 pairs with tan footbeds & gold vamp trim
    # makes them 100% unmistakably pairs of slippers lying in a round basket (never 3 blue claws!).

    slipper_positions = [
        (7,  14),  # Pair 1 - left slipper
        (12, 15),  # Pair 1 - right slipper
        (18, 15),  # Pair 2 - left slipper
        (23, 14),  # Pair 2 - right slipper
    ]

    # Subtle contact shadow under slippers on the basket floor
    for sx, sy in slipper_positions:
        for dy in range(-5, 5):
            for dx in range(0, 5):
                if 0 <= sx + dx < W and 0 <= sy + dy < H:
                    if px[sx + dx, sy + dy] in (straw[3], cedar[4], cedar[3], straw[2]):
                        px[sx + dx, sy + dy] = straw[1]

    # Draw slippers from left/back to right/front so overlapping edges layer cleanly
    for sx, sy in slipper_positions:
        draw_slipper(px, W, H, sx, sy)

    # 5. Re-draw the front braided basket lip ONLY where the slipper mid-soles sit behind the rim,
    # while letting the pointed upturned toes (around sx-2..sx, sy+2..sy+5) rise proudly ABOVE the front lip!
    for x in range(3, 29):
        # Compute front rim y at column x
        norm_x = (x - cx_b) / (rx - 0.9)
        if abs(norm_x) <= 0.96:
            rim_y = int(round(cy_top + (ry - 0.9) * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
            # Keep upturned toe tips rising IN FRONT OF / ABOVE the lip; tuck only lower base edge behind lip
            is_toe_over_lip = False
            for sx, sy in slipper_positions:
                if (sx - 3 <= x <= sx + 1) and (rim_y >= sy + 2):
                    # Toe rises above lip at y <= sy+5, basket lip passes *under* the curled tip
                    if rim_y <= sy + 4:
                        is_toe_over_lip = True
            if not is_toe_over_lip:
                braid = ((x + rim_y) % 2 == 0)
                col_top = straw[4] if (x < 19 and braid) else straw[3]
                put(px, W, H, x, rim_y - 1, col_top)
                put(px, W, H, x, rim_y, straw[2] if braid else straw[3])

    # Small woven side handles on left and right rims of the basket for extra basket silhouette clarity
    # Left handle ear
    for y in range(12, 17):
        put(px, W, H, 1, y, straw[0])
        put(px, W, H, 2, y, straw[4] if y < 15 else straw[3])
    put(px, W, H, 2, 11, straw[0])
    put(px, W, H, 2, 17, straw[0])

    # Right handle ear
    for y in range(12, 17):
        put(px, W, H, 30, y, straw[0])
        put(px, W, H, 29, y, straw[2] if y < 15 else straw[1])
    put(px, W, H, 29, 11, straw[0])
    put(px, W, H, 29, 17, straw[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    s1 = make_cradleboard()
    if s1.size != (32, 48):
        raise ValueError("fa-dune-palm-cradleboard wrong size")
    validate_and_save(s1, os.path.join(out_dir, "fa-dune-palm-cradleboard.png"))

    s2 = make_slipper_basket()
    if s2.size != (32, 32):
        raise ValueError("fa-indigo-slipper-basket wrong size")
    validate_and_save(s2, os.path.join(out_dir, "fa-indigo-slipper-basket.png"))


if __name__ == "__main__":
    main()