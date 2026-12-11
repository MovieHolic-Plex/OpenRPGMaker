#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b06 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is authored pixel-by-pixel via dedicated hand-crafted pixel grids
(zero generic box34/framed_rect templates), adhering strictly to Form-Class Physical-Depth
3/4 orthographic perspective, top-left specular lighting -> rich textured midtones ->
bottom-right shadow volume & grounded cast shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
BATCH_SPEC_PATH = HERE / "jp_city-b06.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b06_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def render_grid(
    rows: list[str],
    legend: dict[str, tuple[str, int]],
    ramps: dict[str, list[tuple[int, int, int, int]]],
    expected_size: tuple[int, int],
    sprite_id: str,
) -> Image.Image:
    w, h = expected_size
    if len(rows) != h:
        raise ValueError(f"{sprite_id}: expected {h} rows, got {len(rows)}")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"{sprite_id} row {y}: expected width {w}, got {len(row)} ({row!r})")
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                if ch not in legend:
                    raise KeyError(f"{sprite_id} ({x},{y}): unknown symbol {ch!r}")
                rname, idx = legend[ch]
                px[x, y] = ramps[rname][idx]
    return img


# =============================================================================
# 1. jp-in-fr-dessert-case (16x32, 1x2, floor, block [[0, 1]])
# Family Restaurant Refrigerated Dessert Showcase (디저트 냉장 진열장):
# - 5px 3/4 brushed stainless steel top hood (y=2..6) + warm LED diffuser strip.
# - Lit two-tier glass vitrine (y=7..19) with deep contrasting chilled-glass
#   backdrop & diagonal glass reflections so every dessert pops brightly:
#   - Upper glass shelf: tall strawberry parfait in stemmed glass (left) +
#     strawberry shortcake wedge on white saucer (right).
#   - Lower glass shelf: glossy caramel custard pudding dome (left) +
#     mint-berry mousse tart slice on saucer (right).
# - Brushed silver refrigeration base (y=20..29) with green power indicator dot
#   and 3 crisp horizontal dark ventilation louver slots, grounded feet & shadow.
# =============================================================================
FR_DESSERT_CASE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & louver slot depth
    "k": ("kuro", 1),       # #201e30 dark vitrine side mullion
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Brushed stainless steel hood & chiller body
    "M": ("steel", 6),      # #cdd2d0 bright top-left stainless highlight
    "m": ("steel", 5),      # #a8aeb0 lit brushed silver top/front
    "s": ("steel", 4),      # #848a92 mid brushed silver body
    "f": ("steel", 3),      # #646874 shaded right silver bevel
    "e": ("steel", 2),      # #484a58 dark steel seam & feet
    # Illuminated chilled-glass interior & tempered glass reflections
    "G": ("glass", 6),      # #c4e0e4 bright glass specular glint & parfait stem
    "g": ("glass", 5),      # #86b8c8 cyan-tinted glass shelf edge
    "v": ("glass", 3),      # #346a86 mid chilled glass interior reflection
    "b": ("glass", 2),      # #224868 rich deep chilled glass backdrop (high contrast!)
    "q": ("glass", 1),      # #162a4a shaded inner vitrine corner
    # Desserts: whipped cream, strawberries, parfait, sponge cake, caramel pudding
    "W": ("white", 6),      # #fcfaf4 whipped cream peak & porcelain saucer
    "w": ("white", 4),      # #e4e0e2 shaded saucer rim
    "C": ("cream", 6),      # #faf3dc warm top LED glow & vanilla cream
    "Y": ("yellow", 5),     # #f8eca0 bright LED bar & pudding highlight
    "y": ("yellow", 4),     # #ecd060 golden custard pudding & cake sponge
    "o": ("yellow", 3),     # #d4ac38 baked sponge / tart crust midtone
    "z": ("orange", 3),     # #d07a2c golden-brown baked tart base
    "n": ("floorwood", 1),  # #5c3020 glossy dark caramel sauce cap on pudding!
    "R": ("red", 4),        # #d86a44 bright red strawberry / cherry topping!
    "r": ("red", 3),        # #b84434 rich strawberry filling layer
    "P": ("pink", 5),       # #f4c8cc strawberry ice cream / berry mousse highlight
    "p": ("pink", 3),       # #c47088 pink berry layer inside parfait
    "L": ("green", 4),      # #68bc74 fresh mint/kiwi garnish & chiller LED!
}

FR_DESSERT_CASE_ROWS = [
    "................",  # 00
    "................",  # 01
    ".KKKKKKKKKKKKKK.",  # 02 back outline of 3/4 stainless hood (x=1..14)
    ".KMMmmmmmmsssfK.",  # 03 3/4 brushed silver top plane (row 1/4)
    ".KMmCCCCCCmmsfK.",  # 04 recessed warm light diffuser on 3/4 top (row 2/4)
    ".KmmmmmmmmsssfK.",  # 05 3/4 brushed silver top plane (row 3/4)
    ".KMMMMmmmmsssfK.",  # 06 crisp 1px front lip of stainless canopy (5px top!)
    ".KkCYYYYYYYYCkK.",  # 07 warm interior LED strip illuminating the glass case
    ".KkGvRWbbbbbqkK.",  # 08 Tier 1: glass glint (Gv) + cherry & cream peak (RW)!
    ".KkvWPWpbbRrbkK.",  # 09 parfait ice-cream scoops (WPWp) + strawberry on cake!
    ".KkbGPWGbWWwbkK.",  # 10 flared parfait glass rim + snowy white shortcake top!
    ".KkbbprgbbyryqK.",  # 11 berry parfait cup layer + strawberry-sponge stripe!
    ".KkbbbGbbbyyoqK.",  # 12 slender crystal parfait stem (G) + golden sponge base!
    ".KkbbGGGbbWWwqK.",  # 13 parfait glass foot (GGG) + white cake saucer (WWw)!
    ".KmGGGGggggvvfK.",  # 14 gleaming cyan-glass middle shelf bar!
    ".KkGvbbbbbbbqkK.",  # 15 Tier 2 upper space + diagonal glass reflection (Gv)
    ".KkvbnnbbbLPbqK.",  # 16 dark caramel cap (nn) on pudding + mint-berry tart top!
    ".KkbYYyybbWPpqK.",  # 17 plump golden custard pudding dome + berry mousse tart!
    ".KkbyyyobbzzokK.",  # 18 custard pudding base + baked golden tart pastry!
    ".KkbWWWWbbWWwkK.",  # 19 twin white porcelain dessert saucers resting on base!
    ".KMMMMMMMMmmmsK.",  # 20 gleaming stainless steel waist sill below glass
    ".KeeeeeeeeeeeeK.",  # 21 crisp shadow seam beneath waist ledge
    ".KMMmmmmssLsfeK.",  # 22 silver refrigeration body + green temp LED dot (L)!
    ".KMmKKKKKKKKfeK.",  # 23 dark horizontal ventilation louver slot #1 (통풍 줄)
    ".KMmssssssssfeK.",  # 24 brushed silver rib between louvers
    ".KMmKKKKKKKKfeK.",  # 25 dark horizontal ventilation louver slot #2 (통풍 줄)
    ".KMmssssssssfeK.",  # 26 brushed silver rib between louvers
    ".KMmKKKKKKKKfeK.",  # 27 dark horizontal ventilation louver slot #3 (통풍 줄)
    ".KmfsssssssseeKS",  # 28 lower silver chiller skirt + right shadow
    ".KKKKKKKKKKKKKKS",  # 29 grounded chiller cabinet bottom outline
    "..KfeK....KfeKS.",  # 30 sturdy dark steel leveling feet + cast shadow
    "..SSSSSSSSSSSS..",  # 31 soft floor cast shadow
]


# =============================================================================
# 2. jp-in-fr-register (16x32, 1x2, floor, block [[0, 1]])
# Family Restaurant Checkout Counter (패밀리 레스토랑 계산대):
# - Compact checkout counter beside entrance:
#   - Left/back on counter: warm cream electronic cash register with glowing
#     GREEN DOT screen (초록 점 화면, zero digits!), white receipt roll peek,
#     clean sloped beige keypad with colored key dots, and cash drawer.
#   - Front-right on counter: plump ROUND GLASS CANDY JAR (둥근 유리 사탕 통)
#     with silver knobbed lid, curved glass highlight & colorful pink, red,
#     yellow, green, orange, teal candies gleaming inside!
#   - Warm polished cedar counter top (6px 3/4 depth) & panelled wooden front.
# =============================================================================
FR_REGISTER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & POS display frame
    "k": ("kuro", 1),       # #201e30 dark display screen background
    "d": ("kuro", 2),       # #2f2e42 POS turret neck
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Cream-beige POS cash register housing & sloped keypad
    "C": ("cream", 6),      # #faf3dc top-left highlight on cream POS register
    "c": ("cream", 5),      # #f2e8c4 smooth cream register top face
    "v": ("cream", 4),      # #e4d6a8 mid cream POS body
    "q": ("cream", 3),      # #cdbd92 sloped keypad bed & front lip
    "p": ("cream", 2),      # #ab9a78 keypad recess & drawer seam
    "W": ("white", 6),      # #fcfaf4 crisp white receipt roll & keycap dot
    # Green dot screen (초록 점 화면 — zero numbers!)
    "E": ("green", 5),      # #a0dca0 bright glowing green screen dot!
    "l": ("green", 3),      # #3c9858 mid green screen dot & green candy!
    # Round glass candy jar (둥근 유리 사탕 통) & colorful candies
    "M": ("steel", 6),      # #cdd2d0 gleaming silver candy-jar lid & key slot
    "m": ("steel", 4),      # #848a92 shaded silver jar lid
    "G": ("glass", 6),      # #c4e0e4 bright curved glass jar specular glint!
    "g": ("glass", 4),      # #5490a8 translucent blue-tinted glass jar edge
    "P": ("pink", 5),       # #f4c8cc bright strawberry-pink candy!
    "R": ("red", 4),        # #d86a44 cherry-red candy & POS cancel key!
    "Y": ("yellow", 5),     # #f8eca0 lemon-yellow candy & POS key!
    "y": ("yellow", 4),     # #ecd060 golden POS function key dot
    "O": ("orange", 4),     # #e8a448 tangerine-orange candy!
    "T": ("teal", 5),       # #a4dcc0 soda-mint cyan candy!
    # Warm cedar/walnut wooden counter top & panelled wooden front (앞판은 나무)
    "H": ("cedar", 6),      # #e6c898 sunlit wooden counter overhang highlight
    "h": ("cedar", 5),      # #d2ac78 polished warm wood counter top
    "w": ("cedar", 4),      # #b88e5c mid cedar counter top & front stile
    "u": ("cedar", 3),      # #9a7048 recessed front wood plank
    "n": ("wood", 3),       # #633f2e warm wood grain groove & right shade
    "a": ("wood", 2),       # #4a2e2c under-lip shadow & deep panel molding
    "x": ("darkwood", 1),   # #22141c recessed darkwood kickplate
}

FR_REGISTER_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..KKKKKKKK......",  # 04 POS display turret top (x=2..9)
    "..KkElElEk......",  # 05 dark screen with glowing GREEN DOTS (초록 점 화면)!
    "..KddddddK......",  # 06 display turret neck
    ".KKKKKKKKK......",  # 07 3/4 back edge of cream POS register (x=1..9)
    ".KCCWWcccK......",  # 08 3/4 register top + white receipt paper roll (WW)!
    ".KCcccccqK.KK...",  # 09 3/4 register lip + round knob of candy jar lid!
    ".KcpWyRpvKKKKK..",  # 10 clean beige keypad dots + silver jar lid (x=9..13)!
    ".KcpWkEpvKMMmK..",  # 11 lower POS keys + gleaming silver jar cap (MMm)!
    ".KCqqqqqqKGGGGK.",  # 12 POS drawer lip + flared glass jar neck (x=9..14)!
    ".KqpdpMpqKGPRgK.",  # 13 POS drawer + round glass candy jar (G, pink P, red R)!
    ".KqqqqqqqKGYlgK.",  # 14 POS base + plump glass jar belly (G, yellow Y, green l)!
    ".KKKKKKKKKPOTgK.",  # 15 POS base seam + colorful candies (pink P, orange O, teal T)!
    ".KhhhhhwwKggggK.",  # 16 warm wood counter top + rounded glass jar bottom!
    ".KhhhhwwwwKKKKwK",  # 17 3/4 wooden counter surface in front of register & jar
    ".KHHHHwwwwuuuunK",  # 18 crisp 1px front overhang lip of wooden counter!
    ".KaaaaaaaaaaaaaK",  # 19 1px under-counter cast shadow onto wooden front
    ".KhwuuuuuuuuunaK",  # 20 upper wooden rail of counter front (앞판은 나무)
    ".KhwanwuanwuanaK",  # 21 recessed wooden vertical plank panels top molding
    ".KhwanwuanwuanaK",  # 22 rich cedar & walnut vertical wood plank grain
    ".KhwanwuanwuanaK",  # 23 warm family-restaurant carpentry front
    ".KhwanwuanwuanaK",  # 24 vertical wood grain panels
    ".KhwanwuanwuanaK",  # 25 vertical wood grain panels
    ".KhwanuuunuuanaK",  # 26 lower bevel catchlight inside recessed wood panels
    ".KwuuuuuuuuuunaK",  # 27 bottom wooden rail molding
    "..KxxxxxxxxxxxKS",  # 28 recessed darkwood kickplate plinth
    "..KKKKKKKKKKKKKS",  # 29 crisp grounded counter base outline
    "...SSSSSSSSSSSS.",  # 30 floor cast shadow
    "................",  # 31
]


# =============================================================================
# 3. jp-in-fr-booth-n (32x16, 2x1, floor, block [[0, 0], [1, 0]])
# Family Restaurant 2-Person Booth Bench, North-Facing (박스석 벤치 북향):
# - Fits cleanly within 32x16 so it sits south of a booth table without
#   occluding the table top!
# - 5px 3/4 top assembly (y=1..5):
#   - Plump sunlit red vinyl backrest top roll (붉은 등받이 윗날, y=2..3) on north
#   - Warm polished cedar wooden cap rail (나무 갓, y=4..5) framing back & sides
# - High crimson-red vinyl back face (붉은 비닐 뒷면, y=6..12) framed by cedar
#   side posts, sculpted into plump bolsters by TWO crisp vertical quilted
#   seams (세로 누빔 둘, x=11 and x=20), over a darkwood plinth & floor shadow.
# =============================================================================
FR_BOOTH_N_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Cedar / walnut wooden cap rail (나무 갓) & side cheek posts
    "C": ("cedar", 6),      # #e6c898 bright top-left wooden cap catchlight
    "c": ("cedar", 5),      # #d2ac78 sunlit cedar cap rail
    "W": ("cedar", 4),      # #b88e5c warm mid-light cedar cap top
    "w": ("cedar", 3),      # #9a7048 aged cedar midtone
    "u": ("wood", 4),       # #7e5536 warm wood cap front lip
    "n": ("wood", 3),       # #633f2e shaded right wood frame
    "d": ("wood", 2),       # #4a2e2c under-cap overhang crease & dark trim
    "z": ("darkwood", 1),   # #22141c recessed darkwood plinth kickplate
    # Plump red vinyl upholstery crest (붉은 등받이 윗날) & quilted back (붉은 비닐 뒷면)
    "R": ("red", 5),        # #ee9a6a bright top-left red vinyl cushion highlight
    "r": ("red", 4),        # #d86a44 vivid red vinyl crest & quilted bolster puff
    "e": ("red", 3),        # #b84434 rich family-restaurant red vinyl midtone
    "a": ("red", 2),        # #8e2a30 shaded red vinyl curve
    "b": ("maple", 2),      # #701c2c deeper burgundy right vinyl shadow
    "x": ("red", 0),        # #3a1030 crisp vertical quilted stitch seam (세로 누빔)!
}

FR_BOOTH_N_ROWS = [
    "................................",  # 00 clean north margin (never overlaps table!)
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 01 crisp north outline (x=1..30)
    ".KcwRRRRrrrrreeaRRRRrrrrreeeanK.",  # 02 붉은 등받이 윗날 (plump 2-seat red vinyl crest!)
    ".KcwrrrreeeeaabrrrrreeeeeaaabnK.",  # 03 rounded red vinyl top roll curving into cap
    ".KCcccWWWWWWWWwwwwwwwwuuuuuunnK.",  # 04 나무 갓 (sunlit 3/4 cedar wooden cap rail!)
    ".KcwuuuuuuuuuuuunnnnnnnnnnnnddK.",  # 05 1px wooden cap front lip (5px deep 3/4 top!)
    ".KcwddddddddddddddddddddddddndK.",  # 06 crisp 1px under-cap shadow onto vinyl back
    ".KcwRrrrreaxRrrrrreaxrrrreebndK.",  # 07 붉은 비닐 뒷면: TWO vertical seams (x=11, x=20)!
    ".KcwRrrrreaxRrrrrreaxrrrreebndK.",  # 08 plump cylindrical shading across vinyl bolsters
    ".KcwrreeeaaxrrreeeeaxrreeaabndK.",  # 09 rich crimson vinyl mid-back + crisp seams (x)
    ".KuwreeeaaaxrreeeeaaxreeaaabndK.",  # 10 smooth vinyl upholstery sheen
    ".KuwreeaaabxreeeaaabxreaaaabndK.",  # 11 lower vinyl bolster curve above base rail
    ".KuwaaaaaabxaaaaaaabxaaaaaabndK.",  # 12 bottom tuck seam of red vinyl upholstery
    ".KndzzzzzzzzzzzzzzzzzzzzzzzzzdKS",  # 13 recessed darkwood plinth kickplate
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 14 crisp grounded bottom outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS",  # 15 grounded bottom-right floor cast shadow
]


# =============================================================================
# 4. jp-in-fr-booth-divider (32x32, 2x2, floor, block [[0, 1], [1, 1]])
# Booth Partition Planter Box (박스석 칸막이 화분):
# - Placed between back-to-back booths to divide sightlines:
#   - Upper half (y=4..16): lush solid-volume indoor foliage clusters (broad
#     glossy schefflera & trailing pothos leaves — solid sunlit green centers
#     with dark under-leaf crevices tucked cleanly beneath each overlapping
#     cluster, zero hollow loop artifacts!).
#   - Middle (y=13..19): 3/4 long cedar planter trough with dark potting soil,
#     sunlit front wooden rim, brass corner pins, and two trailing leaf tips.
#   - Lower half (y=20..30): low cedar/walnut wainscot wooden partition wall
#     with crisp VERTICAL wood plank grain (no checkerboard weave!).
# =============================================================================
FR_BOOTH_DIVIDER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Lush indoor planter foliage (초록 관엽 잎)
    "H": ("foliage", 6),    # #a4d468 bright sun-kissed leaf tip highlight
    "L": ("foliage", 5),    # #73b83e sunlit upper-left broad leaf
    "G": ("foliage", 4),    # #4b8c3c vibrant green leaf blade
    "g": ("foliage", 3),    # #2f6a36 rich mid-green leaf body
    "f": ("foliage", 2),    # #204c2c shaded lower leaf
    "d": ("foliage", 1),    # #163428 deep under-cluster foliage shadow
    "k": ("foliage", 0),    # #0e2024 deepest under-leaf pocket & rim drop shadow
    "M": ("green", 4),      # #68bc74 cool jade-green accent leaf
    "m": ("midori", 4),     # #588868 muted sage-green inner leaf
    # Potting soil & stems
    "s": ("soil", 2),       # #604034 rich dark potting soil inside trough
    "e": ("soil", 1),       # #44282a shaded damp soil pocket
    # Cedar planter trough & wainscot wooden partition (낮은 나무 칸막이)
    "C": ("cedar", 6),      # #e6c898 bright top-left cedar rim catchlight
    "c": ("cedar", 5),      # #d2ac78 sunlit cedar rim & panel bevel
    "w": ("cedar", 4),      # #b88e5c warm cedar wood midtone
    "u": ("cedar", 3),      # #9a7048 recessed cedar vertical plank
    "n": ("wood", 3),       # #633f2e shaded right wood stile & vertical plank seam
    "a": ("wood", 2),       # #4a2e2c dark wood molding & under-ledge shadow
    "z": ("darkwood", 1),   # #22141c recessed darkwood kickplate plinth
    "Y": ("yellow", 4),     # #ecd060 tiny brass corner bracket screw on planter!
}

FR_BOOTH_DIVIDER_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "................................",  # 03
    ".....HLLg.....HLLg.....HLg......",  # 04 organic staggered top leaf crowns!
    "...dHLLGGgd.dHLLGGMd.dHLLGgd....",  # 05 solid sunlit broad leaf clusters!
    "..dHLGGGgfdHLGGGGmgfdHLGGGgfd...",  # 06 full lush foliage volume (no hollow holes!)
    "..HLGGGgfdkLGGGGgmfdkLGGGGgfdk..",  # 07 crisp under-cluster shadow crevices (dk)
    ".dLGGfHLGGgdHLGfHLGGgdHLGGgmfk..",  # 08 second overlapping tier of broad leaves
    ".HLGGfLGGGgfLGGfLGGGgfLGGGGgfdk.",  # 09 rich dense green sightline foliage
    ".kGGgfGGGgfkGGgfGGGGfkGGGgmfkdk.",  # 10 lush lower leaf blades
    "..dfkHLGGgfdkfkHLGGgfdkLGGgfdk..",  # 11 foliage base clusters + trailing shoots
    "..KKdLGGgfdkKKdLGGgfdkKgGGfdkKK.",  # 12 back wooden rim of planter trough peeking!
    "..KwsfGGfdkeswsfGGfdkesgfdkesuK.",  # 13 dark potting soil (s,e) inside 3/4 trough!
    "..KwseHLGfdkeeseHLGfdkeeseeesuK.",  # 14 rich soil bed + two trailing pothos leaves!
    "..KCCcLGGfwwwwwwLGGfwwwwwwuuunK.",  # 15 sunlit 3/4 front planter rim + trailing leaves!
    "..KccccgfkuuuuuuugfkuuuuuuunnnK.",  # 16 1px planter rim lip + trailing leaf tips (gfk)
    "..KYcwwwwkwwwwwwwwkwwwwuuuuunYK.",  # 17 cedar planter box front + brass corner pins (Y)
    "..KnuuuuuuuuuuuuuuuuuunnnnnnnaK.",  # 18 middle cedar molding of planter box
    "..KaaaaaaaaaaaaaaaaaaaaaaaaaaaK.",  # 19 planter base shadow seam
    ".KCCCCccccccccwwwwwwwwuuuuuuuunK",  # 20 stepped 3/4 cap ledge of low wood partition!
    ".KaaaaaaaaaaaaaaaaaaaaaaaaaaaaaK",  # 21 crisp 1px under-ledge shadow
    ".KcwuuuuuuuuuuwcwuuuuuuuuuuuwnaK",  # 22 upper rail of low wooden booth partition
    ".KcwannnnnnnnnwcwannnnnnnnnnwnaK",  # 23 twin recessed wainscot panel top grooves
    ".KcwanwwnuunwwcwcwanwwnuunwwcnaK",  # 24 crisp VERTICAL cedar plank grain (no weave!)
    ".KcwanwwnuunwwcwcwanwwnuunwwcnaK",  # 25 clean vertical timber planks in twin bays
    ".KcwanwunuunwucwcwanwunuunwucnaK",  # 26 natural vertical wood plank shading
    ".KcwancccccccccwanccccccccccwnaK",  # 27 bottom-right bevel catchlight of panels
    ".KcwuuuuuuuuuuunnuuuuuuuuuuuunaK",  # 28 lower wooden partition rail
    ".KnazzzzzzzzzzzzzzzzzzzzzzzzzzaK",  # 29 recessed darkwood plinth kickplate
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 30 crisp grounded bottom outline + shadow
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS",  # 31 grounded bottom-right floor cast shadow
]


# =============================================================================
# 5. jp-in-fr-drink-bar (48x32, 3x2, wall, block [[0, 1], [1, 1], [2, 1]])
# Self-Serve Family Restaurant Drink Bar (드링크 바):
# - Clean 3-tile white laminate counter (흰 카운터, x=1..46, sleek continuous
#   low backsplash + 5px 3/4 white counter top + 3-bay white cabinets).
# - Four distinct self-serve stations arrayed cleanly left-to-right (ZERO text!):
#   1. Left (x=2..12): Twin upside-down stacked cup towers (뒤집어 쌓은 컵 탑,
#      x=2..4 & x=5..7) + wide stainless ice bin brimming with glistening
#      cyan-white ice cubes & silver scoop (얼음 통, x=8..13).
#   2. Center-left (x=14..23): Silver beverage dispenser #1 (은색 음료 디스펜서 1)
#      with 5px 3/4 silver hood, colored button dots, nozzles, & drip tray.
#   3. Center-right (x=25..34): Silver beverage dispenser #2 (은색 음료 디스펜서 2)
#      with 5px 3/4 silver hood, colored button dots, nozzles, & drip tray.
#   4. Right (x=36..45): Commercial espresso/coffee machine (커피 머신) with
#      clear top roasted-bean hopper, dark charcoal/chrome body, indicator dots,
#      chrome dual brew spout, and a white ceramic coffee cup on the drip grate!
# =============================================================================
FR_DRINK_BAR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deep dispensing alcove
    "k": ("kuro", 1),       # #201e30 dark dispenser fascia, coffee body & toe-kick
    "d": ("kuro", 2),       # #2f2e42 charcoal espresso machine top/front
    "b": ("kuro", 3),       # #414257 lit charcoal espresso hood bevel
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # White counter top & 3-bay white under-counter cabinetry (흰 카운터)
    "W": ("white", 6),      # #fcfaf4 bright white counter highlight, cups & mug
    "p": ("white", 5),      # #f2eeea clean white counter top & cabinet door
    "w": ("white", 4),      # #e4e0e2 mid-white cabinet panel
    "q": ("coolwhite", 3),  # #c4cad6 shaded right counter top & door bevel
    "v": ("coolwhite", 2),  # #a4acbe cabinet seam & cup stack rib shadow
    "z": ("coolwhite", 1),  # #8088a0 crisp 1px under-counter overhang shadow
    # Brushed silver beverage dispensers, nozzles, drip trays & ice bin
    "M": ("steel", 6),      # #cdd2d0 bright silver dispenser highlight & scoop
    "m": ("steel", 5),      # #a8aeb0 lit brushed silver hood, nozzles & handles
    "s": ("steel", 4),      # #848a92 mid brushed silver body
    "f": ("steel", 3),      # #646874 shaded right silver side
    "e": ("steel", 2),      # #484a58 dark steel grate & vent seam
    # Ice cubes, glass cup stack & clear coffee-bean hopper
    "C": ("glass", 6),      # #c4e0e4 sparkling ice cube & glass hopper highlight
    "G": ("glass", 5),      # #86b8c8 pale cyan ice cubes & inverted glass tumblers
    "g": ("glass", 3),      # #346a86 deep ice bin shadow & hopper glass tint
    # Roasted coffee beans inside clear hopper
    "u": ("wood", 4),       # #7e5536 lit roasted coffee beans
    "n": ("wood", 2),       # #4a2e2c dark espresso roast coffee beans
    # Colored drink button dots (색 버튼 줄 — 색 점뿐, 글자 없음!)
    "O": ("orange", 4),     # #e8a448 orange soda button dot
    "R": ("red", 4),        # #d86a44 cola / berry red button dot
    "Y": ("yellow", 5),     # #f8eca0 lemon yellow button dot & gauge dot
    "E": ("green", 4),      # #68bc74 melon green button dot & ready LED
    "P": ("pink", 4),       # #e09aa8 peach pink button dot
    "T": ("teal", 4),       # #6cbca0 tonic / calpis cyan button dot
    "L": ("foliage", 5),    # #73b83e green-tea / lime button dot
}

FR_DRINK_BAR_ROWS = [
    "................................................",  # 00
    "................................................",  # 01
    "..............KKKKKKKKKK.KKKKKKKKKK.............",  # 02 tops of twin silver dispensers (x=14..23, 25..34)
    "..............KMMmmmmssK.KMMmmmmssK..KKKKKKK....",  # 03 3/4 silver dispenser hoods + coffee bean hopper!
    "..............KMmeeeemsK.KMmeeeemsK..KCuunugK...",  # 04 dispenser top vents + roasted beans in glass hopper!
    "..KK..........KmmmmmmssK.KmmmmmmssK..KununngK...",  # 05 tall cup stack #1 crown (x=2..3) + roasted beans!
    ".KWWK.........KMMMMmmssK.KMMMMmmssK.KKKKKKKKKK..",  # 06 upside-down cup #1 + 1px front lip of silver hoods!
    ".KvvK.KK......KMkkkkkkfK.KMkkkkkkfK.KMbbbbddkK..",  # 07 cup rib + stack #2 (x=6..7) + 3/4 espresso top!
    ".KWWKKCGK.....KMkOkRkYfK.KMkPkTkYfK.KmbdddddkK..",  # 08 cup stacks + COLORED BUTTON DOTS row 1 (no text!)
    ".KvvKKggK.....KMkkEkkLfK.KMkkEkkOfK.KdkEYkYdkK..",  # 09 stacked rims + button dots + coffee status dots!
    ".KWWKKCGKKKKKKKMmmmmmmfK.KMmmmmmmfK.KmmmmmmmfK..",  # 10 wide ice bin rim (x=8..13) + chrome brew trim!
    ".KvvKKggKMMMMmKMsKmKmKfK.KMsKmKmKfK.KdkKmMmkdK..",  # 11 3/4 steel ice bin collar + SILVER NOZZLES (m)!
    ".KWWKKCGKCCGCGKMkkkkkkfK.KMkkkkkkfK.KdkkkkkkdK..",  # 12 brimming cyan-white ice cubes (CCGCG) + dark bays!
    ".KvvKKggKGCWCGKMkkCGkkfK.KMkkkkkkfK.KdkkWWkkdK..",  # 13 ice cubes + scoop glint (W) + white coffee mug!
    ".KKKKKKKKKggggKMkkggkkfK.KMkkkkkkfK.KdkkWvkkdK..",  # 14 clean counter back edge + ice bin + mug (Wv)!
    ".KWWKkkKgmssssKMkkkkkkfK.KMkkkkkkfK.KdkkkkkkdK..",  # 15 counter top + cup tray + brushed steel ice bin!
    ".KWWppppKmmmmfKMseKeKefK.KMseKeKefK.KmseKeKefK..",  # 16 white counter + ice bin + GRATED DRIP TRAYS!
    ".KWWppppKKKKKKKMMMMmmmsK.KMMMMmmmsK.KddddkkkkKK.",  # 17 crisp front lips of ice bin, drip trays & coffee!
    ".KWWWWppppppppppppppppppppppppppppppppppppqqqqqK",  # 18 spacious 3/4 white counter front strip!
    ".KWWWWWWWWWWWWWWWWppppppppppppppppqqqqqqqqqqqqqK",  # 19 crisp 1px front overhang lip of white counter!
    ".KzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzK",  # 20 1px under-counter overhang shadow
    ".KWWpppppppppppvpppppppppppppppvpppppppppppppqqK",  # 21 3-bay white cabinet front upper rail
    ".KWpwwwwwwwwwwwvpwwwwwwwwwwwwwwvpwwwwwwwwwwwwqqK",  # 22 clean white cabinet doors
    ".KWpwmmmmmmwwwwvpwmmmmmmwwwwwwwvpwmmmmmmwwwwwqqK",  # 23 sleek brushed-silver cabinet handles (mmmmmm)!
    ".KWpwwwwwwwwwwwvpwwwwwwwwwwwwwwvpwwwwwwwwwwwwqqK",  # 24 white cabinet doors mid-body
    ".KWpwwwwwwwwwwwvpwwwwwwwwwwwwwwvpwwwwwwwwwwwwqqK",  # 25 white cabinet doors
    ".KWpwwwwwwwwqqqvwwwwwwwwwwwwqqqvwwwwwwwwwwwwqqqK",  # 26 subtle bottom-right panel shading
    ".KWpqqqqqqqqqqqvqqqqqqqqqqqqqqqvqqqqqqqqqqqqqqqK",  # 27 lower white cabinet rail
    ".KvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvK",  # 28 cabinet bottom trim seam
    ".KkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkKS",  # 29 recessed dark charcoal toe-kick plinth
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 30 crisp grounded bottom outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS",  # 31 grounded bottom-right floor cast shadow
]


# =============================================================================
# 6. jp-in-genkan-door (16x16, 1x1, flat, place: ground)
# Genkan Sliding Door Threshold (현관문 문턱):
# - Viewed from 3/4 above on the ground between entryway & hall:
#   - Left & right dark cedar/walnut door jamb posts (좌우 문틀, x=0..2, 13..15)
#     with 3/4 top caps and vertical jamb faces.
#   - TWO razor-crisp parallel horizontal gleaming brushed-aluminum rails
#     (알루미늄 레일 2줄, y=5 and y=9) set against a dark anodized threshold bed
#     so both parallel metallic rails pop unmistakably!
#   - Left side (x=2..7, y=2..8): end of the slid-open frosted-glass sliding
#     door (한쪽으로 밀린 유리문 끝) resting on Rail #1 with cyan frosted glass
#     and silver pull handle!
# =============================================================================
GENKAN_DOOR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp jamb & door stile outline
    "s": ("asphalt", 0),    # #1c1a2c subtle 1px ground contact shadow
    # Left & right wooden door jambs (좌우 문틀) & sliding door wooden frame
    "C": ("cedar", 5),      # #d2ac78 lit 3/4 top cap of door jamb & door stile
    "w": ("cedar", 3),      # #9a7048 mid cedar door stile top
    "u": ("wood", 3),       # #633f2e vertical wooden jamb & door frame face
    "n": ("wood", 2),       # #4a2e2c shaded door jamb & lower frame
    "x": ("darkwood", 1),   # #22141c deep jamb shadow crease
    # Slid-open frosted glass sliding door end (한쪽으로 밀린 유리문 끝)
    "G": ("glass", 6),      # #c4e0e4 bright frosted glass top/pane glint!
    "g": ("glass", 5),      # #86b8c8 glowing cyan frosted glass pane!
    "v": ("glass", 3),      # #346a86 shaded frosted glass edge
    # Brushed aluminum rails (알루미늄 레일 2줄) on dark anodized sill bed
    "M": ("steel", 6),      # #cdd2d0 gleaming brushed aluminum rail #1 & #2!
    "m": ("steel", 5),      # #a8aeb0 lit aluminum rail & door pull handle
    "f": ("steel", 3),      # #646874 front aluminum sill lip
    "d": ("ibushi", 2),     # #464558 dark anodized threshold bed between rails!
    "e": ("kuro", 1),       # #201e30 crisp dark sliding track groove!
    # Mortar / concrete threshold edge
    "p": ("stone", 3),      # #928484 concrete threshold front step
    "q": ("stone", 2),      # #6d6363 shaded threshold stone base
}

GENKAN_DOOR_ROWS = [
    "................",  # 00
    "................",  # 01
    "KKKKKKKK.....KKK",  # 02 north outline: left jamb + slid door (x=2..7) + right jamb
    "KCCwGGwKKKKKKKCK",  # 03 3/4 top of jambs + frosted glass (GG) in slid door!
    "KCwwggwKdddddKwK",  # 04 3/4 door top frame + dark anodized rear sill lip
    "KKuuuuuKMMMMmKKK",  # 05 slid door front + GLEAMING ALUMINUM RAIL #1 (MMMMm)!
    "KuxGgvMKeeeeeKuK",  # 06 frosted glass (Ggv) + pull (M) + rail #1 track groove!
    "KuxggvuKsddddKuK",  # 07 clear frosted glass door end + dark center sill bed!
    "KuxuuuuKsddddKnK",  # 08 bottom rail of slid-open glass door resting on track #1
    "KuxKKKKKsddddKnK",  # 09 slid door base + dark anodized spacer between rails!
    "KuxMMMMMMMMmmKnK",  # 10 uniform 1px full-width ALUMINUM RAIL #2 (x=3..12)!
    "KuxeeeeeeeeeeKnK",  # 11 continuous dark track groove of rail #2!
    "KunnfffffddddKxK",  # 12 crisp 3/4 front aluminum & stone threshold sill lip
    "KKKKKKKKKKKKKKKK",  # 13 grounded threshold bottom outline
    ".ssssssssssssss.",  # 14 subtle 1px floor contact shadow
    "................",  # 15
]


# =============================================================================
# 7, 8, 9. Kindergarten Kid's Chairs (16x32, 1x2, floor, block [[0, 1]]):
# - jp-in-gy-kid-chair-e (동향: placed West of table, facing East)
# - jp-in-gy-kid-chair-n (북향: placed South of table, facing North)
# - jp-in-gy-kid-chair-w (서향: placed East of table, facing West)
# Shared warm beechwood + sunny yellow kindergarten palette & 3/4 proportions:
# - Soft chamfered/rounded yellow kindergarten backrest (노란 등받이) with
#   explicit 3/4 top thickness (NO flat 2D side-elevation L-chairs!).
# - Generous 4-5px deep 3/4 warm natural WOODEN SEAT top plane + 1px front
#   wooden lip (나무 좌판).
# - Four sturdy wooden child-chair legs in true 3/4 depth + floor shadow!
# =============================================================================
GY_KID_CHAIR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Cheerful kindergarten yellow painted backrest (노란 등받이)
    "Y": ("yellow", 5),     # #f8eca0 bright top-left yellow backrest highlight
    "y": ("yellow", 4),     # #ecd060 sunny kindergarten yellow backrest
    "o": ("yellow", 3),     # #d4ac38 warm golden-yellow midtone
    "z": ("yellow", 2),     # #aa8024 shaded yellow backrest edge & dowel dot
    # Natural warm beech/cedar wooden seat & 4 chunky legs (나무 좌판)
    "C": ("cedar", 6),      # #e6c898 sunlit top-left wooden seat catchlight
    "c": ("cedar", 5),      # #d2ac78 smooth warm wood seat top surface
    "w": ("cedar", 4),      # #b88e5c mid natural wood seat top & lit leg
    "u": ("cedar", 3),      # #9a7048 front wooden seat thickness lip
    "n": ("wood", 3),       # #633f2e shaded outer leg & seat underside
    "d": ("wood", 2),       # #4a2e2c recessed north leg shadow
}

GY_KID_CHAIR_E_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "................",  # 09
    "................",  # 10
    "................",  # 11
    "................",  # 12
    "...KKKK.........",  # 13 rounded north edge of West yellow backrest (x=3..6)
    "..KYYYYK........",  # 14 3/4 yellow backrest top plane (row 1/4)
    "..KYYyoyK.......",  # 15 3/4 yellow backrest top plane (row 2/4)
    "..KYyoozK.......",  # 16 3/4 yellow backrest top + East-facing inner curve
    "..KYYYYoKKKKK...",  # 17 backrest south-top lip + north outline of wood seat!
    "..KyoozKCCccwK..",  # 18 backrest front face + sunlit wood seat top (row 1/5)!
    "..KyoozKCcccwwK.",  # 19 backrest front face + flat wood seat top (row 2/5)!
    "..KyzozKccccwwK.",  # 20 backrest dowel (z) + flat wood seat top (row 3/5)!
    "..KooozKcccwwwK.",  # 21 lower yellow backrest + flat wood seat top (row 4/5)!
    "..KKKKKKuuuuunK.",  # 22 backrest joint + 1px front wood seat lip (row 5/5)!
    "..KKKKKKKKKKKKK.",  # 23 crisp bottom outline of thick wooden seat slab
    "..KwnK.KuK.KwnK.",  # 24 4 separated legs: south (x=3..4,12..13) + north (x=8)!
    "..KwnK.KuK.KwnKS",  # 25 warm recessed north wooden leg clearly visible!
    "..KwnK.KnK.KwnKS",  # 26 north leg lower wood shading
    "..KwnK.KKK.KwnKS",  # 27 recessed north leg grounded cleanly at y=27!
    "..KwnK.....KwnKS",  # 28 sturdy child-proportioned south wooden legs
    "..KKKK.....KKKKS",  # 29 grounded front-south leg feet at y=29
    "...SSSS.....SSSS",  # 30 crisp floor cast shadows
    "................",  # 31
]

GY_KID_CHAIR_N_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "................",  # 09
    "................",  # 10
    "................",  # 11
    "................",  # 12
    "................",  # 13
    "...KKKKKKKKKK...",  # 14 rounded top crown of yellow backrest (x=3..12)
    "..KYYYYYYyyyoK..",  # 15 3/4 yellow backrest top thickness (row 1/2)
    "..KyyyyyyooozK..",  # 16 3/4 yellow backrest top front lip (row 2/2)
    "..KYzyyyyyozoK..",  # 17 yellow backrest rear face + cute dowel pins (z)!
    "..KoooooooozzK..",  # 18 lower bevel of rounded yellow backrest bar
    ".KKyoKKKKKKozKK.",  # 19 backrest posts + flared wooden seat north corners!
    ".KCyoKCCccwozwK.",  # 20 wide open backrest gap + side flare of WOODEN SEAT!
    ".KCcwKCcccwwcwK.",  # 21 full warm natural WOODEN SEAT TOP (나무 좌판)!
    ".KuuuuuuuuuuunK.",  # 22 crisp 1px front wooden seat slab thickness lip!
    ".KKKKKKKKKKKKKK.",  # 23 seat bottom outline (x=1..14 -> symmetric!)
    "..KwnKuKKuKwnK..",  # 24 4 symmetric legs: south (x=3..4,11..12) + north (x=6,9)
    "..KwnKuKKuKwnKS.",  # 25 warm recessed north wooden legs in 3/4 depth!
    "..KwnKnKKnKwnKS.",  # 26 north leg shading
    "..KwnKKKKKKwnKS.",  # 27 north leg feet grounded cleanly at y=27
    "..KwnK....KwnKS.",  # 28 sturdy child-proportioned south wooden legs
    "..KKKK....KKKKS.",  # 29 grounded south leg feet at y=29
    "...SSSS....SSSS.",  # 30 crisp bottom-right floor shadow
    "................",  # 31
]

GY_KID_CHAIR_W_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "................",  # 09
    "................",  # 10
    "................",  # 11
    "................",  # 12
    ".........KKKK...",  # 13 rounded north edge of East yellow backrest (x=9..12)
    "........KYYYYK..",  # 14 3/4 yellow backrest top plane (row 1/4)
    ".......KYYyoyK..",  # 15 3/4 yellow backrest top plane (row 2/4)
    ".......KYyoozK..",  # 16 3/4 yellow backrest top + sunlit West inner face!
    "...KKKKKYYYyoK..",  # 17 north outline of wood seat + backrest south-top lip!
    "..KCCccwKyyozK..",  # 18 sunlit wood seat top (row 1/5) + backrest front face!
    ".KCCcccwKyyozK..",  # 19 flat wood seat top (row 2/5) + backrest front face!
    ".KCccccwKyzozK..",  # 20 flat wood seat top (row 3/5) + backrest dowel (z)!
    ".KccccwwKoozzK..",  # 21 flat wood seat top (row 4/5) + lower backrest!
    ".KuuuuunKKKKKK..",  # 22 1px front wood seat lip (row 5/5) + backrest joint!
    ".KKKKKKKKKKKKK..",  # 23 crisp bottom outline of thick wooden seat slab
    ".KwnK.KuK.KwnK..",  # 24 4 separated legs: south (x=2..3,11..12) + north (x=7)!
    ".KwnK.KuK.KwnKS.",  # 25 warm recessed north wooden leg clearly visible!
    ".KwnK.KnK.KwnKS.",  # 26 north leg lower wood shading
    ".KwnK.KKK.KwnKS.",  # 27 recessed north leg grounded cleanly at y=27!
    ".KwnK.....KwnKS.",  # 28 sturdy child-proportioned south wooden legs
    ".KKKK.....KKKKS.",  # 29 grounded front-south leg feet at y=29
    "..SSSS.....SSSS.",  # 30 crisp floor cast shadows
    "................",  # 31
]


# =============================================================================
# 10. jp-in-gy-net-post (16x48, 1x3, block [[0, 2]])
# Gymnasium Volleyball Post with Rolled Net (배구 지주 — 네트 감음):
# - Cylindrical gleaming silver steel volleyball post with 3/4 elliptical cap
#   and top brass pulley wheel (y=2..8).
# - Tightly rolled volleyball net wrapped round and round the pole (y=8..33):
#   - Closed 4px 3/4 elliptical spiral roll top of crisp WHITE CANVAS HEADBAND
#     (흰 띠) wrapping visibly around the central silver post!
#   - Dark braided diamond-cord volleyball mesh bundle cinched neatly to the
#     pole with two white tie-straps (y=19, y=25), with subtle silver pole
#     glints peeking behind the dark mesh!
#   - Matching spiral-wrapped WHITE CANVAS bottom tape band (y=30..33).
# - Lower exposed silver pole with side brass tension winch crank (y=34..36).
# - Heavy circular gym-blue cast-iron weighted base (둥근 무게 받침, y=37..45)
#   with a full 6px 3/4 elliptical domed top plane, concentric weight ridge,
#   central pole socket collar, thick round rim, and floor shadow!
# =============================================================================
GY_NET_POST_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "k": ("kuro", 1),       # #201e30 dark mesh hollow & pole socket collar
    "d": ("kuro", 2),       # #2f2e42 braided dark volleyball net cord
    "b": ("kuro", 3),       # #414257 lit braided mesh knot highlight!
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Gleaming cylindrical silver volleyball post (은색 배구 지주)
    "M": ("steel", 6),      # #cdd2d0 bright cylindrical silver post highlight
    "m": ("steel", 5),      # #a8aeb0 lit silver post shaft
    "s": ("steel", 3),      # #646874 silver post peeking behind dark net mesh
    "f": ("steel", 2),      # #484a58 shaded right side of cylindrical silver post
    # White canvas net headband & tie-straps (흰 띠)
    "W": ("white", 6),      # #fcfaf4 crisp sunlit white canvas headband
    "w": ("white", 5),      # #f2eeea smooth white canvas spiral wrap
    "q": ("coolwhite", 3),  # #c4cad6 spiral wrap crease & right shade
    "v": ("coolwhite", 1),  # #8088a0 deep canvas seam & shaded right edge
    # Brass pulley wheel & tension winch crank
    "Y": ("yellow", 5),     # #f8eca0 bright brass pulley / crank highlight
    "y": ("yellow", 3),     # #d4ac38 brass winch crank arm
    # Heavy circular painted cast-iron gym weight base (둥근 무게 받침)
    "T": ("tile", 5),       # #92a8b8 sunlit top-left steel-blue weight disc
    "t": ("tile", 4),       # #7088a0 mid steel-blue elliptical weight top
    "u": ("tile", 3),       # #546a88 concentric cast-iron ridge & right top
    "n": ("tile", 2),       # #3e5070 thick cylindrical cast-iron weight side
    "e": ("tile", 1),       # #2c3858 shaded right edge of heavy round base
}

GY_NET_POST_ROWS = [
    "................",  # 00
    "................",  # 01
    "......KKKK......",  # 02 top outline of cylindrical silver post (x=6..9)
    ".....KMMMmK.....",  # 03 3/4 elliptical pole cap top
    ".....KMmmfK.....",  # 04 3/4 elliptical pole cap front lip
    "....KYKMMfK.....",  # 05 top net-pulley wheel (Y) + gleaming silver post!
    ".....KKMMfK.....",  # 06 pulley bracket + cylindrical silver shaft
    "......KMMfK.....",  # 07 exposed upper silver pole above rolled net
    "....KKKMMfKKK...",  # 08 closed back arc of spiral-rolled white headband!
    "...KWWkMMkwwqK..",  # 09 3/4 elliptical spiral roll top around pole (row 1/4)!
    "...KWWwwwwqqvK..",  # 10 spiral-wrapped white canvas top plane (row 2/4)
    "...KWwqqqqqqvK..",  # 11 spiral layer crease on 3/4 top (row 3/4)
    "...KWWwwwwqqvK..",  # 12 crisp front rim of white canvas headband (row 4/4)
    "...KWWwwwwqqvK..",  # 13 thick white canvas top headband (흰 띠)!
    "...KqqqqqqqqvK..",  # 14 stitched lower edge of top white headband
    "....KbkbsdkfK...",  # 15 rolled dark diamond-cord volleyball mesh (배구 네트)!
    "....KdbksmkkK...",  # 16 braided mesh knots (b,d) + silver pole glint (s,m)!
    "....KbkdsdkfK...",  # 17 crisscross dark cord netting wrapped around pole
    "....KdbksmkkK...",  # 18 braided mesh texture
    "...KWWWwwwwqK...",  # 19 white tie-strap #1 cinching the rolled net tight!
    "....KbkdsdkfK...",  # 20 dark diamond volleyball mesh bundle
    "....KdbksmkkK...",  # 21 subtle silver pole glinting inside mesh core
    "....KbkdsdkfK...",  # 22 crisscross dark cord netting
    "....KdbksmkkK...",  # 23 braided mesh texture
    "....KbkdsdkfK...",  # 24 crisscross dark cord netting
    "...KWWWwwwwqK...",  # 25 white tie-strap #2 cinching lower net roll!
    "....KdbksmkkK...",  # 26 braided dark cord netting
    "....KbkdsdkfK...",  # 27 crisscross mesh texture
    "....KdbksmkkK...",  # 28 lower mesh roll
    "...KKqqqqqqqvK..",  # 29 stitched upper seam of bottom white border tape
    "...KWWwwwwqqvK..",  # 30 thick white canvas bottom net tape (흰 띠)!
    "...KWWwwwwqqvK..",  # 31 crisp white canvas bottom band
    "...KWwqqqqqqvK..",  # 32 lower rounded wrap of white canvas band
    "....KKKKKKKKK...",  # 33 curved bottom outline of rolled volleyball net
    "......KMMfKYY...",  # 34 lower silver pole + brass net-tension winch crank!
    "......KMMfKy....",  # 35 winch crank handle on side of silver post
    "......KMMfK.....",  # 36 cylindrical silver post entering round weight base
    "....KKKMMfKKK...",  # 37 back arc of heavy round gym weight base (둥근 무게 받침)!
    "..KKTTTMMfTTtKK.",  # 38 3/4 elliptical weight top wrapping around pole (1/6)!
    ".KTTTTkMMfkttuK.",  # 39 central dark pole collar socket on wide disc (2/6)!
    ".KTTtttkkktttuK.",  # 40 concentric cast-iron ridge on round weight top (3/6)
    ".KTttttttttuuuK.",  # 41 broad circular 3/4 top face of weight disc (4/6)
    "..KTTTTttttuuK..",  # 42 sunlit circular front bevel of weight top (5/6)
    ".KnuuuuuuuuuueK.",  # 43 thick curved upper rim of round cast-iron weight (6/6)
    "..KnnnnnnnnneeKS",  # 44 heavy cylindrical side wall of round weight disc
    "...KKKKKKKKKKKSS",  # 45 curved grounded bottom outline of round weight base
    "....SSSSSSSSSSS.",  # 46 elliptical bottom-right floor cast shadow
    "................",  # 47
]


SPRITES = [
    ("jp-in-fr-dessert-case", (16, 32), FR_DESSERT_CASE_ROWS, FR_DESSERT_CASE_LEGEND),
    ("jp-in-fr-register", (16, 32), FR_REGISTER_ROWS, FR_REGISTER_LEGEND),
    ("jp-in-fr-booth-n", (32, 16), FR_BOOTH_N_ROWS, FR_BOOTH_N_LEGEND),
    ("jp-in-fr-booth-divider", (32, 32), FR_BOOTH_DIVIDER_ROWS, FR_BOOTH_DIVIDER_LEGEND),
    ("jp-in-fr-drink-bar", (48, 32), FR_DRINK_BAR_ROWS, FR_DRINK_BAR_LEGEND),
    ("jp-in-genkan-door", (16, 16), GENKAN_DOOR_ROWS, GENKAN_DOOR_LEGEND),
    ("jp-in-gy-kid-chair-e", (16, 32), GY_KID_CHAIR_E_ROWS, GY_KID_CHAIR_LEGEND),
    ("jp-in-gy-kid-chair-n", (16, 32), GY_KID_CHAIR_N_ROWS, GY_KID_CHAIR_LEGEND),
    ("jp-in-gy-kid-chair-w", (16, 32), GY_KID_CHAIR_W_ROWS, GY_KID_CHAIR_LEGEND),
    ("jp-in-gy-net-post", (16, 48), GY_NET_POST_ROWS, GY_NET_POST_LEGEND),
]


def main() -> None:
    ramps = load_ramps()
    spec = json.loads(BATCH_SPEC_PATH.read_text(encoding="utf-8"))
    spec_map = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in spec["items"]}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated_ids: set[str] = set()

    for sid, size, rows, legend in SPRITES:
        if sid not in spec_map:
            raise KeyError(f"{sid} not found in {BATCH_SPEC_PATH.name}")
        if spec_map[sid] != size:
            raise ValueError(f"{sid}: spec expects {spec_map[sid]}, script has {size}")
        img = render_grid(rows, legend, ramps, size, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, "PNG")
        generated_ids.add(sid)
        print(f"Saved {out_path.relative_to(REPO_ROOT)} ({size[0]}x{size[1]})")

    missing = set(spec_map.keys()) - generated_ids
    if missing:
        raise RuntimeError(f"Missing items from batch spec: {sorted(missing)}")
    print(f"Generated all {len(generated_ids)}/{len(spec_map)} sprites into {OUT_DIR.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
