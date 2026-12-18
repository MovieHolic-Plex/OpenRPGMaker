#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for gothic_manor-b05 (10 items).

Items:
  1. gm-tomb-angel   (16x32) - Kneeling praying angel with folded wings on wide 3/4 plinth
  2. gm-tomb-broken  (16x16) - Broken headstone stump (fractured 3/4 top) + fallen head slab
  3. gm-tomb-chest   (32x32) - Stone chest tomb (10-row 3/4 lid, 3 Gothic panels, corner pillars)
  4. gm-tomb-cross   (16x32) - Thick Gothic stone cross (visible arm/head 3/4 tops) + 2-tier base
  5. gm-tomb-round   (16x16) - Rounded headstone (4-row curved 3/4 stone thickness, carved cross)
  6. gm-urn          (16x32) - Cloth-draped funerary stone urn (ellipse lid) on 3/4 stone plinth
  7. gm-vanity       (32x32) - Cracked oval mirror vanity (7-row 3/4 top, candle, comb, perfume, 2 drawers)
  8. gm-vase-plinth  (16x32) - Blue-and-white porcelain vase (dark open mouth) on museum 3/4 plinth
  9. gm-wheelbarrow  (32x16) - Gravedigger's wooden wheelbarrow (6-row dirt tray, iron wheel, shovel)
 10. gm-willow-dead  (48x64) - Leafless weeping willow (gnarled hollow trunk, roots, hanging strand bundles)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b05_out"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_rgba(c) for c in v] for k, v in data["ramps"].items()}


def render_grid(
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int] | None],
    w: int,
    h: int,
) -> Image.Image:
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} width {len(row)} != {w}: {row!r}"
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                px[x, y] = col
    return img


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_a(img: Image.Image, x: int, y: int) -> int:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


# ---------------------------------------------------------------------------
# 1. gm-tomb-angel (16x32)
# ---------------------------------------------------------------------------
def make_tomb_angel(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    W = R["coolwhite"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "w": W[4],
        "W": W[5],
        "m": M[1],
        "M": M[2],
        "g": M[3],
    }
    rows = [
        "................",  # 0
        "...00......00...",  # 1  twin folded wing peaks
        "..0W60.00.0530..",  # 2  wing tops + bowed head crown outline
        "..0W500WW00430..",  # 3  head 3/4 crown + inner wings
        ".06W45W65424320.",  # 4  feathered arches + sculpted hair
        ".0W525654325420.",  # 5  wing ridge + bowed forehead
        ".06425524224310.",  # 6  wing groove + closed serene eyes (2)
        ".05420454303210.",  # 7  bowed cheek/chin + wing tier
        ".05324522433210.",  # 8  under-chin shadow + shoulders
        ".043156WW432210.",  # 9  praying arms + clasped hands top
        "..03156WW42120..",  # 10 clasped praying hands highlighted
        "..042354432120..",  # 11 under-hand crease + chest robe
        "..042455432110..",  # 12 waist drapery + lower wing tips
        "...0146543210...",  # 13 wing tips taper cleanly into robe
        "....056544320...",  # 14 kneeling robe lap
        "....056543320...",  # 15 draped skirt folds
        "....0554434320..",  # 16 kneeling hem trailing slightly right
        "..000454323210..",  # 17 wide stone plinth back edge
        ".06554543222430.",  # 18 plinth 3/4 top plane (row 1) + robe base
        ".06554321112430.",  # 19 plinth 3/4 top plane (row 2) + cast shadow
        ".06555444443320.",  # 20 plinth 3/4 top plane (row 3 - clear apron)
        ".06665555554430.",  # 21 crisp 1px plinth front arris (row 4)
        ".01111111111110.",  # 22 cornice overhang shadow
        ".04322222222310.",  # 23 plinth front face upper frame
        ".04314433212310.",  # 24 recessed Gothic relief tablet
        ".0431431121M210.",  # 25 tablet carved cross/arch + moss
        ".04g1332221mM10.",  # 26 tablet base + creeping moss
        ".04M23333222210.",  # 27 lower plinth frame
        "0554444443332210",  # 28 stepped wider base 3/4 ledge
        "03gM22222221110I",  # 29 base riser + moss
        "00000000000000II",  # 30 grounded outline + shadow
        "..IIIIIIIIIIIII.",  # 31 contact shadow
    ]
    return render_grid(rows, cmap, 16, 32)


# ---------------------------------------------------------------------------
# 2. gm-tomb-broken (16x16)
# ---------------------------------------------------------------------------
def make_tomb_broken(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    W = R["coolwhite"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "W": W[4],
        "m": M[1],
        "M": M[2],
        "g": M[3],
    }
    rows = [
        "................",  # 0
        "..0000...00.....",  # 1  jagged split headstone fracture peaks
        ".0W655000650....",  # 2  raw fractured 3/4 stone break plane (row 1)
        ".06554655540....",  # 3  jagged stepped break plane (row 2)
        ".05W64256530....",  # 4  front fracture arris + split crack (row 3)
        ".04433144320....",  # 5  crisp vertical carved headstone front face
        ".04432133320....",  # 6  broken engraved cross lower shaft (1)
        ".0g433133210....",  # 7  moss on left + carved cross base
        ".0Mg3333221000..",  # 8  stump lower face + fallen arch crown back
        "065544433066550.",  # 9  stump stepped base + fallen crown 3/4 top
        "03Mm22210W615430",  # 10 stump base riser + fallen crown cross tip
        "0000000056111540",  # 11 stump grounded + fallen arch cross bar
        "..IIIII056515430",  # 12 stump shadow + fallen rounded head front lip
        ".......033322210",  # 13 fallen headstone 2px slab thickness edge
        "........0000000I",  # 14 fallen piece grounded outline + shadow
        ".........IIIIIII",  # 15 grounded contact shadow
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 3. gm-tomb-chest (32x32)
# ---------------------------------------------------------------------------
def make_tomb_chest(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    P = R["pavement"]
    W = R["coolwhite"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "p": P[2],
        "P": P[4],
        "W": W[4],
        "m": M[1],
        "M": M[2],
        "g": M[3],
        "G": M[4],
    }
    rows = [
        "................................",  # 0
        "................................",  # 1
        "................................",  # 2
        "................................",  # 3
        "..0000000000000000000000000000..",  # 4  lid back outline
        ".0666665555555555555255gGGM4430.",  # 5  lid top row 1 (10-row 3/4 slab!)
        ".0655555444444444442444MgMm4430.",  # 6  lid top row 2 + crack + moss
        ".06542222222222222212222Mm24430.",  # 7  lid top row 3 (recessed tablet top)
        ".0654244446W4444444244444544330.",  # 8  lid top row 4 (sword-cross upper arm)
        ".0654246WWWWWWWWWWWWWWW64544330.",  # 9  lid top row 5 (carved relief cross shaft)
        ".0654242226W2222222222234544330.",  # 10 lid top row 6 (carved relief shadow)
        ".065424444624444444444444544330.",  # 11 lid top row 7 (sword-cross lower arm)
        ".06g425555555555555555555544330.",  # 12 lid top row 8 (tablet catchlight edge)
        ".06Gg55555444444444444444443320.",  # 13 lid top row 9 (moss + slab apron)
        ".06GM66666665555555555555544430.",  # 14 lid top row 10 (crisp bright front arris)
        ".03m334444433333333333333322210.",  # 15 heavy overhanging lid molding face
        ".011111111111111111111111111110.",  # 16 deep cornice under-eave shadow
        "..0542111114211111142111114310..",  # 17 pillar capitals + 3 panel tops
        "..0532114114211441142113114310..",  # 18 3 pointed Gothic arch tops
        "..0532145314214653142134214310..",  # 19 lancet arches + center shield boss
        "..0532135314214652142124214310..",  # 20 fluted corner pillars + 3 carved panels
        "..0532134314213542142123214310..",  # 21 panel reliefs
        "..0532134314211421142123g14310..",  # 22 shield point + right panel moss
        "..053213431421333214212gM14310..",  # 23 lower panel fields
        "..05321222142122221421mMm14310..",  # 24 panel base grooves + damp moss
        "..05424444342444443423gM334310..",  # 25 lower molding rail + pillar bases
        "..03212222231222222312m2223210..",  # 26 chest lower necking
        ".0655gGM5555544444444444gGM3320.",  # 27 stepped plinth 3/4 ledge + moss tufts
        ".0433Mm23333333222222222Mm12210I",  # 28 heavy plinth front riser
        ".0211m111111111111111111111110II",  # 29 dark weathered stone foot
        "..000000000000000000000000000III",  # 30 grounded bottom outline + shadow
        "...IIIIIIIIIIIIIIIIIIIIIIIIIIII.",  # 31 grounded contact shadow
    ]
    return render_grid(rows, cmap, 32, 32)


# ---------------------------------------------------------------------------
# 4. gm-tomb-cross (16x32)
# ---------------------------------------------------------------------------
def make_tomb_cross(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    W = R["coolwhite"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "W": W[4],
        "m": M[1],
        "M": M[2],
        "g": M[3],
        "G": M[4],
    }
    rows = [
        "................",  # 0
        "......0000......",  # 1  cross head back outline
        ".....066550.....",  # 2  cross head 3/4 top plane (row 1)
        ".....065540.....",  # 3  cross head 3/4 top plane (row 2)
        ".....0W6650.....",  # 4  cross head crisp front arris (row 3)
        ".....044320.....",  # 5  upper shaft front face
        "....03414220....",  # 6  Celtic ring upper gussets + groove
        "..000541422000..",  # 7  horizontal cross arms back outline
        ".06654414225440.",  # 8  left & right arms 3/4 top + shaft shadow (2)
        ".06554465234430.",  # 9  arms 3/4 top plane (row 2) + center boss
        ".0W6656W5355440.",  # 10 arms crisp front arris (row 3) + boss glint
        ".04433512333220.",  # 11 thick horizontal arms front face
        ".03322433222210.",  # 12 arms lower front face
        "..000244321000..",  # 13 arms bottom outline + ring lower gusset
        "....01414210....",  # 14 lower Celtic ring gusset
        ".....041420.....",  # 15 lower shaft front + carved groove
        ".....042320.....",  # 16 weathered crack on shaft
        ".....044320.....",  # 17 lower shaft
        "....00g43200....",  # 18 moss on shaft foot + tier 1 back edge
        "...065M432430...",  # 19 tier 1 pedestal 3/4 top plane (row 1)
        "...0654443320...",  # 20 tier 1 pedestal 3/4 top plane (row 2)
        "...0665554430...",  # 21 tier 1 crisp front arris (row 3)
        "...0333322210...",  # 22 tier 1 front vertical riser
        "..002233221100..",  # 23 tier 1 base / tier 2 back edge
        ".06554443323430.",  # 24 tier 2 wider pedestal 3/4 top (row 1)
        ".06gM4444433320.",  # 25 tier 2 pedestal 3/4 top (row 2) + moss
        ".06GM6555544430.",  # 26 tier 2 crisp front arris (row 3)
        ".043m3333222210.",  # 27 tier 2 front vertical riser
        ".0322222221gM10I",  # 28 tier 2 lower riser + moss
        ".0000000000000II",  # 29 grounded bottom outline
        "..IIIIIIIIIIIIII",  # 30 grounded contact shadow
        "...IIIIIIIIIIII.",  # 31 contact shadow taper
    ]
    return render_grid(rows, cmap, 16, 32)


# ---------------------------------------------------------------------------
# 5. gm-tomb-round (16x16)
# ---------------------------------------------------------------------------
def make_tomb_round(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    W = R["coolwhite"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "W": W[4],
        "m": M[1],
        "M": M[2],
        "g": M[3],
        "G": M[4],
    }
    rows = [
        "....00000000....",  # 0  rounded arch back outline
        "...0665555440...",  # 1  4-row curved stone thickness top (row 1)
        "..066555544gG0..",  # 2  4-row curved stone thickness top (row 2) + moss
        "..065555444Mg0..",  # 3  4-row curved stone thickness top (row 3)
        "..0W66WWWW6540..",  # 4  4-row curved stone front arch arris (row 4)!
        "..064431133520..",  # 5  front face begins + carved cross top
        "..044431533220..",  # 6  carved cross upper stem + catchlight
        "..044111111220..",  # 7  carved cross horizontal bar
        "..044351533220..",  # 8  carved cross lower stem
        "..04g331533220..",  # 9  carved cross stem + moss fleck
        "..0gM331532210..",  # 10 cross foot + creeping left moss
        ".00Mm3333222100.",  # 11 headstone lower join
        ".06gM5544443320.",  # 12 stepped base stone 3/4 top ledge
        ".03Mm3332222110I",  # 13 base stone front riser
        ".0000000000000II",  # 14 grounded bottom outline + shadow
        "..IIIIIIIIIIIII.",  # 15 contact shadow
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 6. gm-urn (16x32)
# ---------------------------------------------------------------------------
def make_urn(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    S = R["stone"]
    P = R["pavement"]
    W = R["coolwhite"]
    D = R["red"]
    M = R["moss"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": S[0],
        "1": S[1],
        "2": S[2],
        "3": S[3],
        "4": S[4],
        "5": S[5],
        "6": S[6],
        "p": P[1],
        "q": P[2],
        "r": P[3],
        "s": P[4],
        "c": W[1],
        "C": W[2],
        "w": W[3],
        "W": W[4],
        "V": W[5],
        "d": D[1],
        "R": D[2],
        "m": M[1],
        "M": M[2],
        "g": M[3],
    }
    rows = [
        "................",  # 0
        "......0000......",  # 1  acorn finial outline
        "......0640......",  # 2  finial knob
        "....00053000....",  # 3  ellipse lid back rim
        "...0665544430...",  # 4  ellipse lid 3/4 top plane (row 1)
        "...0655554430...",  # 5  ellipse lid 3/4 top plane (row 2)
        "....06655440....",  # 6  ellipse lid front rim highlight (row 3)
        "..000111111000..",  # 7  lid shadow + scroll handles top
        ".0530VWwWWw0310.",  # 8  scroll handles + pale mourning shroud top
        ".0420VVWwCWWw10.",  # 9  diagonal mourning cloth folds over shoulder
        "..020srVVWwCW0..",  # 10 stone urn left + draped mourning cloth
        "...0srqdRVWwW0..",  # 11 crimson hem trim (dR) + pleated hanging cloth
        "...0srqrqdWWc0..",  # 12 gadrooned dark stone ribs + cloth folds
        "...0sqrqpqWCc0..",  # 13 rounded stone urn lower bowl + hanging tail
        "....0rqpqpRC0...",  # 14 urn taper + crimson-edged shroud tip
        ".....0qpqp00....",  # 15 urn lower bowl
        "......0srq0.....",  # 16 slender waisted stem
        "..00000rq10000..",  # 17 stem joins square plinth back edge
        ".065540ssq04320.",  # 18 square plinth 3/4 top (row 1) + urn foot
        ".06554400023320.",  # 19 plinth 3/4 top (row 2) + foot outline
        ".06554432234320.",  # 20 plinth 3/4 top (row 3) + cast shadow
        ".06665555544430.",  # 21 plinth crisp front arris (row 4)
        ".01111111111110.",  # 22 plinth cornice overhang shadow
        "..043222222320..",  # 23 plinth front upper molding
        "..043143321320..",  # 24 recessed plinth front panel
        "..043133221g20..",  # 25 plinth panel + moss
        "..04g132221M10..",  # 26 plinth panel + moss
        ".004M222221m100.",  # 27 lower plinth frame
        ".055gM444333220.",  # 28 stepped wider base 3/4 ledge
        ".032m2222211110I",  # 29 base riser
        ".0000000000000II",  # 30 grounded stone outline + shadow
        "..IIIIIIIIIIIII.",  # 31 contact shadow
    ]
    return render_grid(rows, cmap, 16, 32)


# ---------------------------------------------------------------------------
# 7. gm-vanity (32x32)
# ---------------------------------------------------------------------------
def make_vanity(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    DW = R["darkwood"]
    WD = R["wood"]
    FW = R["floorwood"]
    GL = R["glass"]
    OR = R["orange"]
    RD = R["red"]
    PK = R["pink"]
    CR = R["cream"]
    CW = R["coolwhite"]
    ST = R["steel"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": DW[0],
        "1": DW[1],
        "2": DW[2],
        "3": WD[2],
        "4": WD[3],
        "5": WD[4],
        "6": FW[3],
        "7": FW[4],
        "g": GL[0],  # dark crack fissure
        "a": GL[1],
        "b": GL[2],
        "c": GL[3],
        "d": GL[4],
        "e": GL[5],
        "w": CW[3],
        "W": CW[5],  # razor-sharp mirror crack glint
        "o": OR[2],
        "O": OR[3],
        "G": OR[4],
        "F": OR[5],  # flame / bright gold
        "k": CR[4],
        "K": CR[6],  # candle wax & ivory comb
        "s": ST[3],
        "S": ST[5],  # comb silver teeth
        "r": RD[1],
        "R": RD[3],
        "p": PK[3],
        "P": PK[4],  # perfume crystal bottle
    }
    rows = [
        "................................",  # 0
        ".............00GG00.............",  # 1  gilded crest finial
        "...........0045oGo320...........",  # 2  carved mahogany oval crown
        ".........0045oObbOo3200.........",  # 3  upper oval mirror frame
        "........045oddcbbbgwaO310.......",  # 4  mirror glass + hairline crack top
        ".......045eddcbbbgWaba2210......",  # 5  diagonal razor crack (gW)
        ".......04oddcbbbgWabbaO210......",  # 6  moonlit sheen + crack
        "......004odcbbbgWabbaaO2100.....",  # 7  stanchion tips + mirror
        ".....0424ocbbbgWgwbbaaaO21320...."[0:32],  # 8 (checked below)
    ]
    # Clean explicit 32-char rows:
    rows = [
        "................................",  # 0
        ".............00GG00.............",  # 1  gilded crest finial
        "...........0045oGo320...........",  # 2  carved mahogany oval crown
        ".........0045oObbOo3200.........",  # 3  upper oval mirror frame
        "........045oddcbbbgwaO310.......",  # 4  mirror glass + hairline crack start
        ".......045eddcbbbgWaba2210......",  # 5  diagonal razor crack (gW)
        ".......04oddcbbbgWabbaO210......",  # 6  moonlit glass sheen + crack
        "......004odcbbbgWabbaaO2100.....",  # 7  carved stanchion tips + mirror
        ".....0424ocbbbgWgwbbaaO21320....",  # 8  crack branches cleanly!
        "....0FF04ocbbgWabgWaaaO21G30....",  # 9  candle flame (FF) + brass swivel pins
        "....0GF04obbgWabbbgwaaO21320....",  # 10 glowing flame + fine crack tips
        ".....0K04obgwabbbbbaaaO21310....",  # 11 candle wick + lower oval glass
        "....0KK014oabbbccbbaaO310GFO....",  # 12 wax candle + perfume gold atomizer
        "...00kK0124oObbccbboO3200ORr0...",  # 13 candle shaft + oval bottom + nozzle
        "..056kK564432oOOOOo221445rPp40..",  # 14 7-row 3/4 tabletop (row 1) + perfume neck
        "..065GF44444320000234444rPRRr0..",  # 15 tabletop (row 2) + candle cup + ruby bottle
        "..064OG344KKKKK444444444rRpRr0..",  # 16 tabletop (row 3) + ivory comb spine
        "..06OGGo34sSsSs3444444444rrr20..",  # 17 tabletop (row 4) + brass base + silver teeth
        "..0641134431111344444444311130..",  # 18 tabletop (row 5) + prop contact shadows
        "..0655544444444444444444443330..",  # 19 tabletop (row 6 - front woodgrain)
        "..0777766666666665555555555440..",  # 20 tabletop (row 7 - crisp 1px front arris)
        "..0011111111111111111111111100..",  # 21 deep overhang shadow under tabletop
        "...04111111111100111111111130...",  # 22 2 drawers top inset frame
        "...041333GF33320O1333GF333130...",  # 23 left & right drawers + brass pulls (GF)
        "...041222oO2221001222oO222130...",  # 24 drawers lower frame + pull rings
        "...043222221000..000122222320...",  # 25 scalloped Gothic kneehole arch apron
        "...05401200..........00210430...",  # 26 front legs + recessed darker back legs
        "...0530110............0110320...",  # 27 3/4 offset back legs vs front legs
        "...053000II..........II000320...",  # 28 back legs grounded in shadow
        "...0GO0IIIIIIIIIIIIIIIIII0Oo0...",  # 29 brass toe ferrules on front legs + floor shadow
        "...000IIIIIIIIIIIIIIIIIIII000...",  # 30 front feet grounded
        "....IIIIIIIIIIIIIIIIIIIIIIIII...",  # 31 contact shadow
    ]
    return render_grid(rows, cmap, 32, 32)


# ---------------------------------------------------------------------------
# 8. gm-vase-plinth (16x32)
# ---------------------------------------------------------------------------
def make_vase_plinth(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    WH = R["white"]
    CW = R["coolwhite"]
    BL = R["blue"]
    NV = R["navy"]
    DW = R["darkwood"]
    WD = R["wood"]
    FW = R["floorwood"]
    OR = R["orange"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "n": NV[0],  # deep dark hollow mouth interior
        "N": NV[1],  # dark ceramic/cobalt outline (no pure black)
        "u": NV[2],
        "b": BL[1],
        "B": BL[2],
        "c": BL[3],
        "C": BL[4],
        "w": CW[1],
        "q": CW[2],
        "v": WH[3],
        "V": WH[4],
        "W": WH[5],
        "H": WH[6],  # specular porcelain glaze highlight
        "0": DW[0],
        "1": DW[1],
        "2": DW[2],
        "3": WD[2],
        "4": WD[3],
        "5": WD[4],
        "6": FW[3],
        "o": OR[2],
        "G": OR[4],
        "F": OR[5],
    }
    rows = [
        "................",  # 0
        "....NNNNNNNN....",  # 1  porcelain rim back outline
        "...NHWWWWWWVN...",  # 2  flared mouth back porcelain lip
        "...NHbnnnnbbN...",  # 3  deep dark hollow mouth interior (n)!
        "...NWbnnnnbqN...",  # 4  symmetric elliptical mouth + inner wall
        "....NHHHHHWVN...",  # 5  crisp front elliptical mouth rim
        ".....NCWWBBN....",  # 6  waisted neck cobalt key-fret band
        "....NWcWcBvwN...",  # 7  neck upright cobalt leaf motif
        "...NWHcVWBvqwN..",  # 8  shoulder cobalt lotus collar
        "..NWHHWCBWVcqwN.",  # 9  specular glaze (HH) + upper belly scroll
        ".NWHHWWVVcCBvqwN",  # 10 wide baluster belly + cobalt peony
        ".NWWcCWWCBBCVqwN",  # 11 rich blue-and-white floral medallion
        ".NWCBBCWWcBVvqwN",  # 12 left & center cobalt scroll wrap
        ".NWWcVWWVWcCBqwN",  # 13 white porcelain glaze + right motif
        "..NWVWWCBBCVvqN.",  # 14 lower belly cobalt cloud scroll
        "..NVWWVcWWcBqwN.",  # 15 tapering lower porcelain body
        "...NVWcVWWBqwN..",  # 16 lower petal border
        "..00NVBWWVBqN00.",  # 17 vase foot meets mahogany plinth back
        ".0544NCVVVBN3320",  # 18 museum plinth 3/4 top (row 1) + cobalt foot
        ".05443NNNNN12320",  # 19 museum plinth 3/4 top (row 2) + foot base
        ".054443211233320",  # 20 museum plinth 3/4 top (row 3) + cast shadow
        ".066655555444430",  # 21 crisp 1px mahogany plinth front arris
        ".0000ooooooo0000",  # 22 cornice overhang shadow + gilt beading
        "..0431111111310.",  # 23 mahogany plinth front upper frame
        "..0421GFGFo1210.",  # 24 brass museum gallery plaque (row 1)
        "..0421oooo11210.",  # 25 brass museum gallery plaque (row 2)
        "..0421222211210.",  # 26 recessed walnut panel
        ".004322222212100",  # 27 plinth lower frame
        ".065544444333220",  # 28 stepped museum base 3/4 ledge
        ".03222221111110I",  # 29 darkwood base riser
        ".0000000000000II",  # 30 grounded outline + shadow
        "..IIIIIIIIIIIII.",  # 31 contact shadow
    ]
    return render_grid(rows, cmap, 16, 32)


# ---------------------------------------------------------------------------
# 9. gm-wheelbarrow (32x16)
# ---------------------------------------------------------------------------
def make_wheelbarrow(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    DW = R["darkwood"]
    WD = R["wood"]
    FW = R["floorwood"]
    SL = R["soil"]
    EA = R["earth"]
    ST = R["steel"]
    KR = R["kuro"]
    CH = R["cha"]
    I0 = R["ink"][0]

    cmap = {
        ".": None,
        "I": I0,
        "0": DW[0],
        "1": DW[1],
        "2": WD[1],
        "3": WD[2],
        "4": WD[3],
        "5": WD[4],
        "6": FW[3],
        "7": FW[4],
        "k": KR[0],
        "K": KR[1],
        "s": ST[2],
        "S": ST[4],
        "H": ST[6],  # iron wheel rim & spade blade
        "d": SL[0],
        "e": SL[1],
        "f": SL[2],
        "g": SL[3],
        "E": EA[3],  # grave dirt mound highlights
        "c": CH[2],
        "C": CH[5],
        "Y": CH[7],  # ash-wood shovel shaft & D-handle
    }
    rows = [
        "...........................000..",  # 0  shovel D-handle top
        "..........0000000........00CYc0.",  # 1  heaped grave-dirt crest + D-grip loop
        ".......000fEEggfe000000.0CYc0c0.",  # 2  6-row open tray back rim + dirt mound + grip
        "......054egEEEgSHffde450CYc000..",  # 3  tray interior (row 2) + rich soil + spade top
        "......05edfgEgHHSSfgdCYc30......",  # 4  tray interior (row 3) + iron spade sunk in soil
        "..kkk.05edfggSHSsCYcgfe3300000..",  # 5  wheel top + tray interior (row 4) + back handle
        ".kSHSk05eedfggSsfeggffe43444320.",  # 6  iron tire glint + tray interior (row 5) + handle
        "kSsksSk776666666666665554000000.",  # 7  spokes + tray front wooden rim (row 6 of mouth!)
        "kSsHsS0s4444444444444s330.......",  # 8  iron hub (H) + upper plank + corner straps
        "kS45544s3333333333333s235666650.",  # 9  wooden axle fork + plank + front handle lit
        "kSsksSk011111111111111123333320.",  # 10 lower wheel spokes + plank seam + front handle
        ".kSSSk..0s3333333333s220000000..",  # 11 wheel lower tire + lower plank + iron straps
        "..kkk...0000000000120430........",  # 12 wheel grounded + back leg (12) + front leg (43)
        "..IIIIIII.IIIIIIII110430........",  # 13 grounded shadow under wheel & tub + legs
        "...IIIIIIIIIIIIIII000320II......",  # 14 legs grounded + shadow
        "...................IIIIIII......",  # 15 leg contact shadow
    ]
    return render_grid(rows, cmap, 32, 16)


# ---------------------------------------------------------------------------
# 10. gm-willow-dead (48x64)
# ---------------------------------------------------------------------------
def draw_disc(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - cy) / max(ry, 0.5)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def draw_limb(
    img: Image.Image,
    pts: list[tuple[float, float, float]],
    dark: tuple[int, int, int, int],
    mid: tuple[int, int, int, int],
    lit: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
) -> None:
    """Sculpt an organic tapered woody bough with upper-left moonlight."""
    steps = 48
    samples: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        for s in range(steps):
            t = s / steps
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    samples.append(pts[-1])

    for x, y, r in samples:
        if r >= 1.1:
            draw_disc(img, x, y, r + 0.7, r + 0.7, outline)
        else:
            put(img, round(x), round(y), outline)
            put(img, round(x) + 1, round(y), outline)
    for x, y, r in samples:
        if r >= 1.0:
            draw_disc(img, x, y, r, r, dark)
        else:
            put(img, round(x), round(y), mid)
    for x, y, r in samples:
        if r >= 1.2:
            draw_disc(img, x - 0.3, y - 0.3, max(0.7, r * 0.75), max(0.7, r * 0.75), mid)
    for x, y, r in samples:
        if r >= 1.4:
            draw_disc(img, x - 0.45 * r, y - 0.45 * r, max(0.6, r * 0.45), max(0.6, r * 0.45), lit)
        elif r >= 0.85:
            put(img, round(x - 0.3), round(y - 0.4), lit)


def draw_weeping_strand(
    img: Image.Image,
    x0: int,
    y0: int,
    length: int,
    sway: int,
    cols: list[tuple[int, int, int, int]],
    outline: tuple[int, int, int, int] | None = None,
    fork_at: int | None = None,
) -> None:
    """Draw a slender cascading dead willow whip tapering cleanly at tip."""
    for dy in range(length):
        t = dy / max(1, length - 1)
        dx = round(sway * (t * t))
        x = x0 + dx
        y = y0 + dy
        if t < 0.3:
            c = cols[0]
        elif t < 0.74:
            c = cols[1]
        else:
            c = cols[2]
        # Keep lower 3px fine single-pixel thread tips without dark side clumping
        if outline is not None and dy < length - 3 and dy % 3 == 1 and get_a(img, x + 1, y) == 0:
            put(img, x + 1, y, outline)
        put(img, x, y, c)
        if dy in (5, 12, 19, 26) and dy < length - 4:
            side = -1 if (x0 + dy) % 2 == 0 else 1
            put(img, x + side, y, cols[1] if side < 0 else cols[2])
        if fork_at is not None and dy == fork_at:
            fdir = -1 if sway <= 0 else 1
            for fdy in range(1, min(6, length - dy - 1)):
                put(img, x + fdir * ((fdy + 1) // 2), y + fdy, cols[2])


def make_willow_dead(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    DW = R["darkwood"]
    WD = R["wood"]
    CD = R["cedar"]
    CH = R["cha"]
    MS = R["moss"]
    I0 = R["ink"][0]
    AS0 = R["asphalt"][0]

    # 1. Two-tone grounded contact shadow (3/4 base + weeping canopy drip shadow)
    draw_disc(img, 25, 58, 16.5, 4.2, I0)
    draw_disc(img, 24, 57, 12.5, 3.2, AS0)
    draw_disc(img, 24, 57, 10.5, 2.5, DW[0])

    # 2. Background weeping willow strands (receding behind trunk & main fork)
    bg_cols = [WD[1], DW[2], DW[1]]
    bg_strands = [
        (9, 15, 29, -1),
        (12, 13, 31, 0),
        (15, 11, 27, -1),
        (18, 9, 20, 0),
        (29, 10, 21, 1),
        (32, 12, 30, 0),
        (35, 13, 32, 1),
        (39, 16, 29, 1),
    ]
    for sx, sy, slen, ssway in bg_strands:
        draw_weeping_strand(img, sx, sy, slen, ssway, bg_cols, outline=None, fork_at=slen // 2)

    # 3. Recessed back roots (higher y, darker tone)
    draw_limb(img, [(21, 51, 2.2), (16, 52, 1.5), (12, 53, 0.9)], DW[1], DW[2], WD[2], DW[0])
    draw_limb(img, [(27, 51, 2.2), (32, 52, 1.5), (37, 54, 0.9)], DW[1], DW[2], WD[1], DW[0])

    # 4. Ancient gnarled S-curved trunk
    trunk_pts = [
        (24.0, 54.0, 5.2),
        (23.2, 47.0, 4.5),
        (22.5, 40.0, 4.2),
        (23.0, 33.0, 3.9),
        (23.8, 25.5, 3.8),
    ]
    draw_limb(img, trunk_pts, DW[2], WD[2], WD[4], DW[0])

    # Foreground spreading claw roots (3/4 depth)
    draw_limb(img, [(21, 53, 2.6), (16, 56, 1.8), (11, 58, 1.0)], DW[2], WD[2], CD[3], DW[0])
    draw_limb(img, [(22.5, 54, 2.4), (19.5, 58, 1.6), (17, 60, 0.9)], DW[2], WD[3], CD[3], DW[0])
    draw_limb(img, [(25.5, 54, 2.4), (28, 58, 1.6), (30, 60, 0.9)], DW[1], WD[2], WD[3], DW[0])
    draw_limb(img, [(27, 53, 2.5), (33, 56, 1.7), (38, 58, 0.9)], DW[1], WD[1], WD[3], DW[0])

    # Bark furrows & moonlit ridges on trunk
    for y in range(26, 54):
        for x in range(18, 23):
            if get_a(img, x, y) == 255 and get_a(img, x - 1, y) == 255 and get_a(img, x - 2, y) == 0:
                put(img, x, y, CD[4] if y % 3 != 0 else WD[5])
        if y % 2 == 0:
            put(img, 22 + (y // 5) % 2, y, DW[1])
            put(img, 25, y, DW[1])

    # Organic teardrop hollow knot cavity in trunk (y=37..45)
    hollow_spans = {
        37: (23, 23),
        38: (23, 24),
        39: (22, 24),
        40: (22, 25),
        41: (22, 25),
        42: (22, 25),
        43: (22, 24),
        44: (23, 24),
    }
    for hy, (hx0, hx1) in hollow_spans.items():
        put(img, hx0 - 1, hy, WD[4] if hy < 42 else WD[3])
        for hx in range(hx0, hx1 + 1):
            put(img, hx, hy, DW[0])
        put(img, hx1 + 1, hy, DW[2])
    put(img, 23, 36, CD[3])
    put(img, 23, 45, CH[3])
    put(img, 24, 45, WD[2])

    # Damp cemetery moss patches at root flare
    moss_pts = [
        (19, 53, MS[3]), (20, 53, MS[2]), (20, 54, MS[1]),
        (15, 56, MS[3]), (16, 56, MS[2]),
        (26, 55, MS[2]), (27, 55, MS[1]), (27, 56, MS[2]),
    ]
    for mx, my, mc in moss_pts:
        put(img, mx, my, mc)

    # 5. Major forked arched weeping-willow crown boughs (bold readable main Y-forks)
    boughs = [
        ([(23.2, 25.5, 3.0), (19.0, 17.0, 2.3), (13.5, 10.0, 1.6), (8.0, 11.5, 1.1), (4.5, 16.0, 0.8)], True),
        ([(22.0, 27.5, 2.5), (15.5, 21.0, 1.8), (9.0, 19.5, 1.3), (4.0, 23.0, 0.9)], True),
        ([(24.0, 24.5, 2.7), (23.5, 14.0, 2.0), (25.5, 6.5, 1.4), (29.5, 7.5, 1.0)], True),
        ([(19.5, 15.5, 1.7), (17.5, 8.0, 1.3), (14.0, 5.5, 0.9), (10.5, 7.5, 0.8)], True),
        ([(25.0, 25.5, 2.9), (30.5, 16.0, 2.2), (36.5, 10.0, 1.5), (41.5, 12.5, 1.1), (44.0, 17.0, 0.8)], False),
        ([(30.0, 15.0, 1.6), (32.5, 8.0, 1.2), (36.0, 6.5, 0.9), (39.0, 8.5, 0.8)], False),
        ([(25.8, 27.5, 2.4), (33.0, 21.0, 1.8), (39.5, 19.5, 1.3), (44.5, 23.5, 0.9)], False),
    ]
    for pts, is_left_lit in boughs:
        if is_left_lit:
            draw_limb(img, pts, DW[2], WD[3], CD[4], DW[0])
        else:
            draw_limb(img, pts, DW[1], WD[2], WD[4], DW[0])

    # Crisp dead skyward twig spikes along top crown
    sky_twigs = [
        [(14, 5), (13, 3), (12, 2)],
        [(25, 6), (25, 4), (24, 2)],
        [(27, 6), (28, 4), (29, 3)],
        [(35, 6), (36, 4), (37, 3)],
        [(9, 10), (7, 8), (6, 7)],
        [(40, 11), (42, 9), (43, 8)],
    ]
    for tw in sky_twigs:
        for tx, ty in tw:
            put(img, tx, ty, CD[4] if tx < 26 else WD[3])
            if get_a(img, tx + 1, ty) == 0:
                put(img, tx + 1, ty, DW[0])

    # 6. Foreground cascading bundles of thread-like dead weeping willow branches
    lit_whip = [CD[4], WD[4], WD[2]]
    mid_whip = [WD[4], WD[3], DW[2]]
    shd_whip = [WD[3], WD[2], DW[1]]

    fg_strands = [
        # Left & far-left cascading curtains
        (3, 23, 23, -1, lit_whip, 11),
        (5, 16, 33, -1, lit_whip, 16),
        (7, 13, 37, -1, mid_whip, 20),
        (9, 11, 35, 0, lit_whip, 14),
        (11, 10, 39, -1, mid_whip, 22),
        (13, 8, 36, 0, lit_whip, 18),
        (15, 19, 28, -1, mid_whip, 13),
        (16, 9, 32, 0, lit_whip, 19),
        # High center strands kept short so main fork & hollow trunk read cleanly
        (18, 12, 16, -1, mid_whip, 9),
        (21, 13, 10, 0, lit_whip, None),
        (25, 7, 12, 0, lit_whip, 6),
        (28, 8, 13, 0, mid_whip, 7),
        (30, 13, 16, 1, shd_whip, 9),
        # Right & far-right staggered cascading curtains
        (32, 10, 33, 0, mid_whip, 17),
        (33, 20, 27, 1, shd_whip, 13),
        (35, 8, 38, 1, mid_whip, 21),
        (37, 10, 36, 0, shd_whip, 18),
        (39, 9, 39, 1, mid_whip, 16),
        (41, 12, 34, 1, shd_whip, 20),
        (43, 14, 33, 1, shd_whip, 15),
        (45, 19, 26, 0, shd_whip, 12),
    ]
    for sx, sy, slen, ssway, scols, sfork in fg_strands:
        draw_weeping_strand(img, sx, sy, slen, ssway, scols, outline=DW[0], fork_at=sfork)

    # Re-accent bold moonlit bark highlight on the main Y-fork crotch (y=21..26)
    for fx, fy, fc in [
        (21, 24, CD[4]), (22, 25, WD[4]), (20, 22, CD[4]),
        (26, 24, WD[4]), (27, 23, WD[4]),
    ]:
        put(img, fx, fy, fc)

    # Occasional dried dead amber-brown catkin/leaf flecks clinging to strands
    dead_buds = [
        (6, 31, CH[4]), (10, 26, CH[5]), (13, 37, CH[3]),
        (16, 22, CH[4]), (35, 28, CH[3]), (39, 35, CH[4]), (43, 29, CH[3]),
    ]
    for bx, by, bc in dead_buds:
        put(img, bx, by, bc)

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps()

    sprites: dict[str, Image.Image] = {
        "gm-tomb-angel": make_tomb_angel(R),
        "gm-tomb-broken": make_tomb_broken(R),
        "gm-tomb-chest": make_tomb_chest(R),
        "gm-tomb-cross": make_tomb_cross(R),
        "gm-tomb-round": make_tomb_round(R),
        "gm-urn": make_urn(R),
        "gm-vanity": make_vanity(R),
        "gm-vase-plinth": make_vase_plinth(R),
        "gm-wheelbarrow": make_wheelbarrow(R),
        "gm-willow-dead": make_willow_dead(R),
    }

    expected_sizes = {
        "gm-tomb-angel": (16, 32),
        "gm-tomb-broken": (16, 16),
        "gm-tomb-chest": (32, 32),
        "gm-tomb-cross": (16, 32),
        "gm-tomb-round": (16, 16),
        "gm-urn": (16, 32),
        "gm-vanity": (32, 32),
        "gm-vase-plinth": (16, 32),
        "gm-wheelbarrow": (32, 16),
        "gm-willow-dead": (48, 64),
    }

    for name, img in sprites.items():
        assert img.size == expected_sizes[name], f"{name}: {img.size} != {expected_sizes[name]}"
        out_path = OUT_DIR / f"{name}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
