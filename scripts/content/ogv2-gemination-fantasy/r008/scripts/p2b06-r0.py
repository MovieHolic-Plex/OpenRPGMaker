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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put_grid(img, grid, cmap, ox=0, oy=0):
    px = img.load()
    w, h = img.size
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != "." and ch != " ":
                nx, ny = ox + x, oy + y
                if 0 <= nx < w and 0 <= ny < h:
                    px[nx, ny] = cmap[ch]


def verify_sprite(img, expected_size, name):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r, g, b)} not in palette at ({x}, {y})")


def make_lotus_lamp():
    # fa-elven-lotus-lamp: 16x32 px
    # Closed amber-glass lotus bud upright in a dark bronze calyx,
    # pointed petals meeting at the crown (visible 3/4 top convergence),
    # three broad metal leaves forming the tripod foot.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    amber = PAL["orange"]
    glow = PAL["yellow"]
    bronze = PAL["cha"]
    shd = PAL["ink"]

    cmap = {
        # Contact shadow
        "s": shd[0],
        "S": shd[1],
        # Amber glass lotus bud (0=outline .. 5=brightest amber, Y=inner core glow)
        "0": amber[0],
        "1": amber[1],
        "2": amber[2],
        "3": amber[3],
        "4": amber[4],
        "5": amber[5],
        "Y": glow[5],
        # Dark bronze calyx & tripod leaf foot
        "b": bronze[0],
        "B": bronze[1],
        "c": bronze[2],
        "C": bronze[3],
        "d": bronze[4],
        "D": bronze[5],
        "e": bronze[6],
    }

    # 16 columns x 32 rows
    # Top 35% of bud (rows 2..9) shows 3/4 top plane of overlapping pointed petals
    # converging at crown (cols 7-8, rows 2-3), lit from top-left.
    # Middle (rows 10..18) shows front/side curved amber glass petals with inner glow.
    # Lower calyx (rows 17..23) wraps bud in dark bronze sepals.
    # Foot (rows 23..30) spreads 3 broad bronze metal leaves (left, front-center, right) + contact shadow.
    grid = [
        "................",  # 0
        ".......00.......",  # 1  crown tip
        "......0540......",  # 2  top convergence
        ".....05Y430.....",  # 3  3/4 top petal tips meeting
        "....04505320....",  # 4  upper petal seams visible from above
        "...0454043210...",  # 5  top plane of back/side/front petals
        "...05Y4044310...",  # 6  top-left highlight on upper dome
        "..045430343210..",  # 7  overlapping upper petal ridges
        "..054345432210..",  # 8  front-top petal arch
        "..04435Y533210..",  # 9  transition from top dome to front face
        "..04345Y542210..",  # 10 amber glass body (warm glowing core)
        "..04345Y432310..",  # 11
        "..032045420210..",  # 12 petal overlap seam lines
        "..032104302210..",  # 13
        "..b3221002211b..",  # 14 calyx tips clasping glass
        "..bC22233211Bb..",  # 15 bronze sepal points rising
        "..bdC033210CBb..",  # 16
        "..bdeC0210cCBb..",  # 17 dark bronze calyx cup
        "...bdDCbbCcBb...",  # 18
        "...bCdDCCcCBb...",  # 19 calyx bowl
        "....bCdcCcBb....",  # 20 stem collar
        "....bbCdcBbb....",  # 21
        "...bdCbCCbCcb...",  # 22 top of 3 broad metal foot leaves
        "..bdeDCbbCcCBb..",  # 23 left leaf, center ridge, right leaf
        ".bdedCbddbcCCBb.",  # 24 broad tripod leaves spreading
        ".bdeCbdDDcbCCBb.",  # 25 top planes of the 3 bronze leaves
        ".bdCbbdeDCbbCBb.",  # 26 front leaf curving forward
        ".bbSsbdeDCbsSbb.",  # 27 side leaf tips + soft shadow
        "..ss.bdDDCb.ss..",  # 28 front broad metal leaf tip
        ".....bbCCbb.....",  # 29 front leaf rim
        ".....sbbbbS.....",  # 30 contact shadow under front leaf
        "......ssss......",  # 31
    ]

    put_grid(img, grid, cmap)
    return img


def draw_fern_stalk_and_coil(px, pts_stalk, width_stalk, cx, cy, rx, ry, jade, flip=False):
    # Helper to draw stout jade stem rising from moss and topped with a broad forward-facing 3/4 spiral disc
    # Draw stem segments from base to coil neck
    for i in range(len(pts_stalk) - 1):
        x0, y0 = pts_stalk[i]
        x1, y1 = pts_stalk[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            fx = x0 + (x1 - x0) * t
            fy = y0 + (y1 - y0) * t
            hw = width_stalk
            for dy in range(-1, 2):
                for dx in range(-hw, hw + 1):
                    px_x = int(round(fx)) + dx
                    px_y = int(round(fy)) + dy
                    if 0 <= px_x < 32 and 0 <= px_y < 32:
                        if dx == -hw or dx == hw:
                            col = jade[0]
                        elif dx < 0:
                            col = jade[4] if dx == -hw + 1 else jade[3]
                        elif dx == 0:
                            col = jade[3]
                        else:
                            col = jade[1]
                        px[px_x, px_y] = col

    # Draw stout curled spiral disc (3/4 view: top thickness rim + broad front spiral face)
    # Top thickness arc (back/top plane of coiled fiddlehead)
    top_shift = max(2, ry // 2)
    for y in range(cy - ry - top_shift, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            if not (0 <= x < 32 and 0 <= y < 32):
                continue
            # Front disc normalized coords
            nx = (x - cx) / (rx + 0.35)
            ny = (y - cy) / (ry + 0.35)
            d_front = nx * nx + ny * ny

            # Back/top thickness plane shifted up-left slightly for 3/4 depth
            bx = (x - (cx - (0.4 if not flip else -0.4))) / (rx + 0.35)
            by = (y - (cy - 1.8)) / (ry * 0.82 + 0.35)
            d_top = bx * bx + by * by

            if d_front <= 1.0:
                # Outline of front disc
                if d_front > 0.72:
                    # Outer edge of front face: top-left rim gets bright jade highlight where top meets front, bottom-right gets dark outline
                    if ny < -0.25 and nx < 0.35:
                        px[x, y] = jade[5]
                    elif nx > 0.45 or ny > 0.45:
                        px[x, y] = jade[0]
                    else:
                        px[x, y] = jade[2]
                else:
                    # Spiral pattern on broad forward-turned disc
                    ang = math.atan2(ny, -nx if flip else nx)
                    r = math.sqrt(d_front)
                    # Archimedean spiral groove
                    spiral_val = (r * 2.6 - (ang + math.pi) / (2 * math.pi)) % 1.0
                    if r < 0.22:
                        # Tight inner eye of crozier
                        px[x, y] = jade[0] if (nx > 0.05 or ny > 0.05) else jade[4]
                    elif spiral_val < 0.28:
                        # Dark spiral crease between curled coils
                        px[x, y] = jade[1] if r > 0.42 else jade[0]
                    elif spiral_val < 0.58:
                        # Lit top-left side of coil ridge
                        if nx + ny < -0.15:
                            px[x, y] = jade[5]
                        elif nx + ny < 0.25:
                            px[x, y] = jade[4]
                        else:
                            px[x, y] = jade[3]
                    else:
                        px[x, y] = jade[3] if (nx + ny < 0.1) else jade[2]
            elif d_top <= 1.0 and y <= cy:
                # Visible 3/4 top/back thickness of the broad curled disc
                if d_top > 0.68:
                    px[x, y] = jade[0]
                else:
                    # Top plane strongly lit from top-left
                    if bx < 0.2:
                        px[x, y] = jade[5] if bx < -0.2 else jade[4]
                    else:
                        px[x, y] = jade[3]


def make_fern_crozier():
    # fa-elven-fern-crozier: 32x32 px
    # Three stout jade fiddleheads rise at different heights from a bronze moss cushion,
    # with their tightly curled tips turned forward like broad spiral discs.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    jade = PAL["green"]      # 6 shades of rich jade green
    midori = PAL["midori"]   # muted jade highlights/accents
    moss = PAL["moss"]       # olive-bronze moss tones
    bronze = PAL["straw"]    # warm bronze-gold moss highlights
    cha = PAL["cha"]         # deep bronze cushion shadow/outline
    shd = PAL["ink"]

    # 1. Soft contact shadow under the bronze moss cushion (rows 27..30)
    for y in range(25, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.8
            ny = (y - 27.6) / 3.0
            if nx * nx + ny * ny <= 1.0:
                px[x, y] = shd[0] if nx * nx + ny * ny < 0.72 else shd[1]

    # 2. Back/Tallest jade fiddlehead (center-back, rises highest: y=2..22)
    draw_fern_stalk_and_coil(
        px,
        pts_stalk=[(15, 22), (15, 17), (15, 12)],
        width_stalk=2,
        cx=15, cy=8, rx=5, ry=4,
        jade=jade, flip=False
    )

    # 3. Bronze moss cushion (rows 19..29): lush 3/4 dome of bronze-olive moss tufts
    # Drawn around the base of back stalk, then front two stalks emerge from its middle/front top plane
    rng = random.Random(4207)
    for y in range(19, 30):
        for x in range(3, 29):
            # Cushion silhouette with organic tufted lobes
            lobe = 0.08 * math.sin(x * 0.9) + 0.06 * math.cos(y * 1.1)
            nx = (x - 15.5) / 11.8
            ny = (y - 24.3) / 4.7
            d = nx * nx + ny * ny + lobe
            if d <= 1.0:
                if d > 0.80 or y == 29:
                    px[x, y] = cha[0] if y > 23 else moss[0]
                else:
                    # 3/4 top plane of cushion (y <= 24) vs steeper front face (y > 24)
                    light = -nx * 0.55 - ny * 0.75 + rng.uniform(-0.12, 0.12)
                    if y <= 23 and light > 0.25:
                        px[x, y] = bronze[4] if (x + y) % 3 == 0 else moss[4]
                    elif light > 0.05:
                        px[x, y] = bronze[3] if (x * 3 + y) % 4 == 0 else moss[3]
                    elif light > -0.28:
                        px[x, y] = bronze[2] if (x + y * 2) % 3 == 0 else moss[2]
                    elif light > -0.55:
                        px[x, y] = cha[3] if (x + y) % 2 == 0 else moss[1]
                    else:
                        px[x, y] = cha[1]

    # Re-anchor center-back stalk base into cushion top with moss tufts overlapping root
    for dx, dy, c in [(-2, 0, moss[0]), (-1, 0, jade[3]), (0, 0, jade[2]), (1, 0, jade[1]), (2, 0, moss[0]),
                      (-1, 1, moss[3]), (0, 1, bronze[3]), (1, 1, moss[2])]:
        px[15 + dx, 21 + dy] = c

    # 4. Medium jade fiddlehead (left, rises to mid-height: coil centered at (8, 13))
    draw_fern_stalk_and_coil(
        px,
        pts_stalk=[(10, 24), (9, 20), (8, 16)],
        width_stalk=2,
        cx=8, cy=13, rx=4, ry=4,
        jade=jade, flip=True
    )

    # 5. Shortest stout jade fiddlehead (right-front, coil centered at (23, 16))
    draw_fern_stalk_and_coil(
        px,
        pts_stalk=[(21, 25), (22, 22), (23, 19)],
        width_stalk=2,
        cx=23, cy=16, rx=4, ry=4,
        jade=jade, flip=False
    )

    # 6. Crisp hand-tuned spiral details & moss overlaps at the 3 bases so each reads cleanly at 1x
    # Tall center spiral crisp center & specular dot
    spiral_tall = [
        "..0000000..",
        ".055554430.",
        "05400004320",
        "05045540310",
        "04050040310",
        "04044300210",
        "03200003210",
        ".033443210.",
        "..0022100..",
    ]
    jmap = {"0": jade[0], "1": jade[1], "2": jade[2], "3": jade[3], "4": jade[4], "5": jade[5], "M": midori[6]}
    put_grid(img, spiral_tall, jmap, ox=10, oy=3)
    px[13, 4] = midori[6]
    px[14, 4] = jade[5]

    # Left medium spiral crisp face (ox=4, oy=9, 9x9)
    spiral_left = [
        "..00000..",
        ".0555430.",
        "054000420",
        "050454020",
        "040403010",
        "032003210",
        ".0333210.",
        "..00100..",
    ]
    put_grid(img, spiral_left, jmap, ox=4, oy=9)
    px[6, 10] = midori[6]

    # Right short stout spiral crisp face (ox=19, oy=12, 9x8)
    spiral_right = [
        "..00000..",
        ".0554430.",
        "053000320",
        "040453010",
        "040300210",
        "032033210",
        ".0233210.",
        "..00100..",
    ]
    put_grid(img, spiral_right, jmap, ox=19, oy=12)
    px[21, 13] = midori[6]

    # Small overlapping bronze-moss tufts hugging the front two stalk bases
    tufts = [
        (8, 24, moss[3]), (9, 25, bronze[3]), (10, 25, moss[4]), (11, 25, moss[2]), (12, 24, cha[3]),
        (19, 25, bronze[3]), (20, 26, moss[3]), (21, 26, bronze[4]), (22, 26, moss[2]), (23, 25, cha[2]),
        (14, 24, bronze[4]), (15, 25, moss[3]), (16, 24, bronze[3]), (16, 26, cha[3]),
    ]
    for tx, ty, tc in tufts:
        px[tx, ty] = tc

    # Small scale notches along the stout stems for botanical texture
    for sx, sy, sc in [(14, 14, jade[5]), (16, 15, jade[1]), (14, 18, jade[4]), (16, 19, jade[1]),
                       (9, 19, jade[4]), (11, 21, jade[1]), (21, 22, jade[4]), (23, 23, jade[1])]:
        px[sx, sy] = sc

    return img


def make_winged_seed():
    # fa-elven-winged-seed: 32x16 px
    # Giant fallen maple seed (double samara) spreads two rose-gold paddle wings
    # in a shallow V (back-left and back-right), with a pair of plump brown kernels
    # touching the ground at the front-center joint. Strict 3/4 top-down view.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Rose-gold ramp: aka (warm rose-copper-gold, 8 shades) + pink accent
    rg = PAL["aka"]
    pk = PAL["pink"]
    # Plump brown kernels: wood / cedar
    br = PAL["wood"]
    cd = PAL["cedar"]
    shd = PAL["ink"]

    cmap = {
        # Contact shadow
        "s": shd[0],
        "S": shd[1],
        # Rose-gold paddle wings (0=darkest outline .. 7=brightest rose-gold highlight, P=rosy sheen)
        "0": rg[0],
        "1": rg[1],
        "2": rg[2],
        "3": rg[3],
        "4": rg[4],
        "5": rg[5],
        "6": rg[6],
        "7": rg[7],
        "P": pk[4],
        # Plump brown kernels at front joint (k=darkest wood outline .. H=glossy seed highlight)
        "k": br[0],
        "m": br[1],
        "n": br[2],
        "o": br[3],
        "p": br[4],
        "q": br[5],
        "r": br[6],
        "H": cd[5],
    }

    # 32 columns x 16 rows
    # Shallow V layout in 3/4 top-down:
    # - Left paddle wing sweeps from front-center joint (cols 12..14, rows 9..11) out and up-left to (cols 1..3, rows 2..7).
    # - Right paddle wing sweeps from front-center joint (cols 17..19, rows 9..11) out and up-right to (cols 28..30, rows 2..7).
    # - Broad top planes of both wings show delicate rose-gold veining (thickened leading costal margin + branching veins),
    #   plus a visible 1-2px front thickness edge along the lower rim so it reads solidly in 3/4 top-down.
    # - Pair of plump brown rounded kernels sit side-by-side at the front joint (cols 12..19, rows 8..14), touching the ground.
    grid = [
        "................................",  # 0
        "..00000..................00000..",  # 1  outer upper wing tips
        ".06776500..............00665540.",  # 2  thickened rose-gold costal top rims
        "06776565400..........00566544320",  # 3  broad paddle tips (top plane)
        "0765P54654300......0045654P43320",  # 4  delicate veins across rose-gold blades
        "06545654543320....03454543443210",  # 5  shallow V inner curve
        ".04345654432210..02344543433210.",  # 6  wing blades narrowing toward seed joint
        "..022345543321k00k223443332110..",  # 7  front thickness rim of outer wings + kernel tops
        "...s012344321kqrrpk223332210s...",  # 8  pair of plump brown kernels rising at joint
        "....ss001221kqrHHpqmk122100ss...",  # 9  left & right kernel domes (top-left lit)
        ".......ss00kqprmkqponk00ss......",  # 10 central seam between paired kernels
        "..........skqpmkkrponks.........",  # 11 plump front faces of the two kernels
        "..........skponkknommks.........",  # 12 lower front volume touching ground
        "...........skmmkskmmks..........",  # 13 twin rounded kernel bases
        "...........sssss.sssss..........",  # 14 soft contact shadow on ground
        "................................",  # 15
    ]

    put_grid(img, grid, cmap)
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-lotus-lamp", (16, 32), make_lotus_lamp()),
        ("fa-elven-fern-crozier", (32, 32), make_fern_crozier()),
        ("fa-elven-winged-seed", (32, 16), make_winged_seed()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()