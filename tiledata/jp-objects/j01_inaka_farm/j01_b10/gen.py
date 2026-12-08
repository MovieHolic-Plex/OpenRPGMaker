#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for J01 (j01_inaka_farm) Final Batch j01_b10:
Japanese Rural Summer Vacation & Paddy-Ridge Micro-Vignettes (10 sprites).

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            hx = hx.lstrip("#")
            rgb = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_palette()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class PixCanvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def grid(self, ox: int, oy: int, rows: list[str], legend: dict[str, tuple[int, int, int, int] | None]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                col = legend[ch]
                if col is not None:
                    self.set(ox + dx, oy + dy, col)

    def save(self, path: Path) -> Image.Image:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path)
        return self.img


# ---------------------------------------------------------------------------
# 1. jp-j01-harvest-baskets-jp (32x16, Form-Class C)
#    Woven bamboo harvest baskets (takekago) brimming with glossy purple
#    eggplants, bright red tomatoes, and crisp green cucumbers.
# ---------------------------------------------------------------------------
def make_harvest_baskets() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # grounded contact shadow
        # Bamboo basket ramp
        "b": C("straw", 0),      # dark bamboo outline
        "B": C("straw", 1),      # deep weave
        "w": C("straw", 2),      # mid bamboo
        "W": C("straw", 3),      # sunlit weave
        "y": C("straw", 4),      # bright rim weave
        "Y": C("straw", 5),      # top rim highlight
        "c": C("cedar", 2),      # warm rattan tie
        # Plump red tomatoes
        "r": C("red", 1),        # deep tomato shadow
        "R": C("red", 3),        # mid tomato red
        "T": C("red", 4),        # bright tomato
        "H": C("white", 6),      # glossy 1px shine
        # Crisp green cucumbers & calyx stems
        "g": C("foliage", 1),    # dark stem/cucumber outline
        "G": C("foliage", 3),    # rich cucumber green
        "k": C("foliage", 4),    # mid-bright cucumber
        "K": C("foliage", 5),    # sunlit cucumber ridge
        "l": C("foliage", 6),    # crisp cucumber tip
        # Glossy purple eggplants (nasu)
        "p": C("ink", 0),        # deep aubergine outline
        "P": C("ink", 1),        # dark purple body
        "m": C("rooftile", 1),   # glossy purple-plum mid (#562945)
        "M": C("pink", 1),       # rich warm aubergine (#6a3050)
        "e": C("pink", 4),       # soft lilac-pink highlight
    }
    rows = [
        "............gKl.................",
        "...........gKkg.................",
        "....g...g.gGKkg.................",
        "..rTHr.rTHrGKkgg....g....g......",
        ".rRTRRrRTRRGKkgKg..gPp..gPp.....",
        ".bYRTRrRTRRgKkgKyb.pHmPgpHmPp...",
        ".bWyRRRRRRRgGkgYwbpPeMmPpHmMPp..",
        "..bYyYwYyWwYyWwYybPpPMmPpPeMmPp.",
        "..bBwBwBwBwBwBwBbbYpPMmPpPMmPYb.",
        "..bWbwBwBwBwBwBwb.bWyPpPppMmYwb.",
        "...bBwBwBwBwBwBb..bYyWwYyWwYyYb.",
        "...bcBwbWwbWwbcb...bWwbWwbWwbwbS",
        "....bbbBwwwBbbbS...bBwbWwbWwbBbS",
        "....SSSbbbbbbSSSS...bbBwBwBwbbSS",
        ".......SSSSSSSSS.....SbbbbbbbbSS",
        "......................SSSSSSSSS.",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-harvest-baskets-jp.png")


# ---------------------------------------------------------------------------
# 2. jp-j01-rubber-boots-hose (32x16, Form-Class C)
#    Mud-spattered dark-green Japanese farm rubber boots (nagagutsu) standing
#    beside a conical straw hat, white cotton work gloves, and curved sickle.
# ---------------------------------------------------------------------------
def make_rubber_boots() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Dark-green rubber boots (nagagutsu) + mud splatters
        "d": C("foliage", 0),    # dark rubber outline
        "i": C("ink", 0),        # deep hollow boot opening
        "g": C("midori", 1),     # dark green rubber shadow
        "G": C("midori", 2),     # mid-dark farm boot green
        "M": C("midori", 4),     # sunlit rubber highlight
        "L": C("midori", 5),     # crisp rubber gloss
        "u": C("soil", 1),       # dark mud sole
        "U": C("soil", 3),       # dried brown mud cake
        "e": C("earth", 3),      # light dried mud speckle
        # Woven straw farm sunhat (mugiwara / sugegasa)
        "s": C("straw", 0),      # dark straw edge
        "w": C("straw", 1),      # shaded straw
        "W": C("straw", 2),      # mid straw weave
        "y": C("straw", 3),      # golden straw
        "Y": C("straw", 4),      # sunlit straw
        "H": C("straw", 5),      # crown highlight
        "r": C("red", 2),        # hat ribbon shadow
        "R": C("red", 3),        # hat ribbon red
        # White cotton work gloves (gunte) with yellow wrist cuff
        "c": C("white", 1),      # glove outline/shadow
        "C": C("white", 4),      # cotton mid
        "V": C("white", 6),      # bright white cotton
        "k": C("yellow", 3),     # yellow gunte knit cuff
        "K": C("yellow", 4),     # bright yellow cuff
        # Curved steel farm sickle (kama)
        "h": C("cedar", 1),      # handle outline
        "a": C("cedar", 3),      # wood handle mid
        "A": C("cedar", 5),      # wood handle highlight
        "t": C("steel", 1),      # dark blade spine
        "T": C("steel", 4),      # steel blade mid
        "Z": C("steel", 6),      # razor gleaming edge
    }
    rows = [
        "..ddddd.........................",
        ".diiiiiddddd....................",
        ".dMLGGdiiiiid....ssyyss.........",
        "..dMGGddMLGGd..ssYYHHYYss.......",
        "..dMGGg.dMGGd.sWYyYYYYyYWs......",
        "..dMGGg.dMGGdsWwyRRRRRRywWstttt.",
        "..dMeGg.dMGGdswYyYYYYYYyYwtZZZZt",
        "..dUGGg.dMeGg.sswWyyyyWwssZTTZTT",
        ".dGUGGg.dUGGg...ssssssss..Z..tZT",
        "dMLUUugddMUugd..cVVccVVc.....tZT",
        "dUeUUuudMLUUugd.cVCCcVCCc...hAZt",
        "duuuuuudUeUUuudScCkKcCkKc..hAahS",
        ".SSSSSSduuuuuudSScccSccc..hAahS.",
        "........SSSSSSSS..SSSSSS.hAahS..",
        ".........................hhhSS..",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-rubber-boots-hose.png")


# ---------------------------------------------------------------------------
# 3. jp-j01-watermelon-bucket-w (32x16, Form-Class C)
#    Galvanized metal wash tub filled with cold shimmering well water chilling
#    a striped green watermelon and sky-blue glass Ramune bottles!
# ---------------------------------------------------------------------------
def make_watermelon_bucket() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Galvanized zinc wash tub (tarai)
        "t": C("steel", 0),      # dark steel outline
        "d": C("steel", 1),      # deep zinc shadow
        "m": C("steel", 2),      # shaded zinc wall
        "M": C("steel", 3),      # mid galvanized steel
        "z": C("steel", 4),      # light zinc
        "Z": C("steel", 5),      # bright rim
        "W": C("steel", 6),      # specular metal lip
        # Cold shimmering well water & Ramune glass
        "b": C("glass", 1),      # deep bottle/water outline
        "w": C("glass", 3),      # cool water mid-deep
        "c": C("glass", 4),      # turquoise cold water / Ramune glass
        "C": C("glass", 5),      # shimmering cyan water / bottle highlight
        "I": C("glass", 6),      # bright water glint / ice-cold shine
        # Ramune bottle cap & label accents
        "p": C("blue", 4),       # iconic sky-blue Ramune plastic cap
        "P": C("blue", 5),       # cap highlight
        "r": C("red", 3),        # tiny red label dot
        "V": C("white", 6),      # pure white specular & label band
        # Striped green summer watermelon (suika)
        "k": C("foliage", 0),    # dark tiger stripe & outline
        "g": C("foliage", 2),    # shaded melon green
        "G": C("foliage", 4),    # rich watermelon green
        "L": C("foliage", 5),    # bright sunlit melon green
    }
    rows = [
        ".....kkkkkk.....................",
        "....kGLVLkGkk......pp...........",
        "...kGLkGkLGkGk....bPPb...pp.....",
        "...kGkLGkGLkGk...bCcIb..bPPb....",
        "..tzGkLGkGLkGzt..bCIcb..bCIb....",
        ".tWZkGkLGkGkGbcCbbCIcbZtbcIb....",
        "tdZwcCkkkkkkcCcICcCIcwZdtbCIb...",
        "tMZwcICcwcICcwcICcICcwZMtbVrIb..",
        ".tZZWWZZZZWWWWZZZZWWZZZtbcVrIb..",
        ".tMmzMZMmzMZZMmzMZMmzMdtbcCcIb..",
        "..tdmmddmmzZZzmmddmmddt.bcCIcb..",
        "..tMmzMZMmzMZZmzMZMmzMt.bcCcIbS.",
        "...tdmMZMmzMZZmzMZmmdtS.bbcCbbS.",
        "...SSttttttttttttttttSSS.bbbbSS.",
        ".....SSSSSSSSSSSSSSSSSS..cSSSS..",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-watermelon-bucket-w.png")


# ---------------------------------------------------------------------------
# 4. jp-j01-mosquito-coil-porch (32x16, Form-Class C)
#    White ceramic pig mosquito-coil burner (katoributa) with tiny smoke curl,
#    round uchiwa fan, and glass of iced barley tea (mugicha).
# ---------------------------------------------------------------------------
def make_mosquito_coil_porch() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Delicate smoke wisp rising from snout
        "s": C("coolwhite", 3),
        "q": C("coolwhite", 5),
        "Q": C("white", 6),
        # White ceramic pig (katoributa)
        "o": C("white", 0),      # soft grey-purple ceramic outline
        "d": C("coolwhite", 1),  # shaded ceramic belly
        "c": C("white", 3),      # mid ceramic
        "C": C("white", 5),      # bright white glaze
        "W": C("white", 6),      # pure glaze highlight
        "p": C("pink", 3),       # inner ear / snout accent
        "i": C("ink", 0),        # dark interior hollow & eye
        "g": C("foliage", 3),    # green mosquito coil inside
        "G": C("foliage", 5),    # coil highlight
        "e": C("orange", 4),     # glowing coil ember dot!
        "w": C("steel", 2),      # black-steel wire carry arch
        # Round uchiwa paper fan (white + red goldfish motif + bamboo handle)
        "f": C("cream", 1),      # fan rim shadow
        "F": C("cream", 6),      # crisp cream-white fan paper
        "r": C("red", 3),        # red goldfish motif on uchiwa
        "R": C("red", 4),        # bright motif accent
        "b": C("straw", 2),      # bamboo handle dark
        "B": C("straw", 4),      # bamboo handle light
        # Iced barley tea (mugicha) in clear glass on cedar coaster
        "l": C("glass", 2),      # glass outline
        "L": C("glass", 5),      # glass rim cyan glint
        "t": C("floorwood", 1),  # deep roasted mugicha tea
        "T": C("floorwood", 3),  # rich amber barley tea
        "a": C("orange", 3),     # glowing amber tea highlight
        "u": C("cedar", 1),      # wooden coaster edge
        "U": C("cedar", 3),      # wooden coaster top
    }
    rows = [
        "................qQ..............",
        "...............sQ...............",
        "......wwww.....sq...............",
        ".....w....wo..oo.s..............",
        "....oooooooWpoWpo.......lWWWl...",
        "...oCWWWWWWWCWWCo.......lLWLl...",
        "..oCWWiiiWWWWiWWoo......ltWtl...",
        ".ooCWigGgiWWWWWWpio.fff.lTaTl...",
        "..oCWigegiWWWWWWpiofFWFflTaTl...",
        "..odCWiiiiCCCCCCdofFFrRFflTaTl..",
        "...odcCCCCCCCCCdo.fFrRFFfltttl..",
        "....oodddddddddo...fFFFfluUUul..",
        "....oCoS....oCoS....fffbuUUUUub.",
        "....oooSS...oooSS...SSbBuuuuuuSS",
        ".....SSSS....SSSS....bbSSSSSSSS.",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-mosquito-coil-porch.png")


# ---------------------------------------------------------------------------
# 5. jp-j01-bug-net-cage-summer (32x16, Form-Class C)
#    Boku no Natsuyasumi kid's summer treasure vignette: green insect-catching
#    net, clear plastic bug cage with dark rhinoceros beetle, and straw hat.
# ---------------------------------------------------------------------------
def make_bug_net_cage() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Kid's straw hat (left)
        "s": C("straw", 0),
        "w": C("straw", 1),
        "W": C("straw", 2),
        "y": C("straw", 3),
        "Y": C("straw", 4),
        "H": C("straw", 5),
        "r": C("red", 2),
        "R": C("red", 3),
        # Plastic bug cage (center: blue slotted lid + orange strap + clear body + kabutomushi)
        "b": C("blue", 1),       # lid dark edge
        "B": C("blue", 3),       # sky-blue lid mid
        "P": C("blue", 4),       # bright blue lid
        "L": C("blue", 5),       # lid highlight
        "o": C("orange", 3),     # carry cord
        "O": C("orange", 4),     # bright orange cord
        "c": C("glass", 3),      # clear cage frame edge
        "C": C("glass", 5),      # translucent cage side
        "I": C("glass", 6),      # clear plastic glint
        "V": C("white", 6),      # top hatch & specular
        "k": C("darkwood", 0),   # kabutomushi dark shell & horn!
        "K": C("darkwood", 3),   # beetle mahogany shell highlight
        "u": C("cedar", 3),      # perch twig inside cage
        # Green insect-catching net (right hoop & mesh + diagonal bamboo pole)
        "n": C("green", 1),      # dark net outline/fold
        "g": C("green", 2),      # mid-dark mesh
        "G": C("green", 3),      # vibrant summer green mesh
        "m": C("green", 4),      # bright green mesh weave
        "M": C("green", 5),      # sunlit airy mesh dot
        "t": C("steel", 3),      # wire net hoop
        "T": C("steel", 6),      # bright wire hoop rim
        "p": C("cedar", 1),      # bamboo pole outline
        "a": C("cedar", 4),      # bamboo pole mid
        "A": C("straw", 4),      # sunlit bamboo pole
    }
    rows = [
        "......................tttt......",
        "..............oOOo...tTTmmnn....",
        ".............o....o.tTGmGMmGnn..",
        "............bPLVVLPbtTGmGmGMmGn.",
        "...ssyyss...bBBBBBBbtTMmGmGmGMgn",
        "..sYYHHYYs..cICCkCIctTGmGmGmGMgn",
        "..sYyYYyYs..cICkKCIc.tTTgmGmGgmn",
        ".swRRRRRRws.cIkkKCIc.pAtnggmmnn.",
        "sWwyYYYYywWscICukCIcpAap..nnnn..",
        "sWyYYYYYYyWscICuuCIpAap.........",
        "sswwYYYYwwssbBBBBBpAapS.........",
        ".ssssssssssS.bbbbbpAapS.........",
        "..SSSSSSSSSS..SSSpAapSS.........",
        "................pAapS...........",
        "................pppSS...........",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-bug-net-cage-summer.png")


# ---------------------------------------------------------------------------
# 6. jp-j01-rice-balls-thermos (32x16, Form-Class C)
#    Paddy-ridge break-time woven straw mat laid with crisp nori-wrapped
#    triangular onigiri rice balls, yellow takuan pickles, and retro green thermos.
# ---------------------------------------------------------------------------
def make_rice_balls_thermos() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Woven goza straw mat with green cloth hem
        "m": C("midori", 1),     # dark green cloth trim
        "M": C("midori", 3),     # green cloth border
        "y": C("straw", 3),      # straw weave mid
        "Y": C("straw", 4),      # straw weave light
        # Green bamboo leaf (sasa) plate under onigiri
        "l": C("foliage", 2),
        "L": C("foliage", 4),
        # Crisp white triangular onigiri + dark roasted nori wrap
        "o": C("coolwhite", 2),  # rice shadow edge
        "w": C("white", 4),      # shaded rice
        "W": C("white", 5),      # fluffy white rice
        "V": C("white", 6),      # bright rice apex
        "n": C("kuro", 0),       # crisp dark nori seaweed
        "N": C("kuro", 2),       # nori sheen
        # Yellow takuan radish pickles
        "k": C("yellow", 2),
        "K": C("yellow", 4),
        "Q": C("yellow", 5),
        # Retro Showa green thermos flask (mahobin) + red cap + small tea cup
        "r": C("red", 1),
        "R": C("red", 3),
        "P": C("red", 4),
        "g": C("foliage", 0),    # thermos dark outline
        "G": C("foliage", 2),    # dark retro green
        "f": C("green", 2),      # mid retro green
        "F": C("green", 3),      # bright retro green
        "E": C("green", 4),      # thermos cylinder highlight
        "c": C("cream", 5),      # retro cream stripe / cup body
        "t": C("moss", 4),       # green tea inside small cup
    }
    rows = [
        ".......................rPPr.....",
        "......................rPRRPr....",
        "......................gcrrcg....",
        ".......oVo............gFEfGg....",
        "......oVWVo...oVo.....gFEfGg....",
        "..mmmmwVVVwmmoVWVomm..gFEfGgmmm.",
        ".mMMMMwWnWwMMwVVVwMMmmgcrrcgMMMm",
        ".mMyYywnNnwYywWnWwYyrttgEfGgYyMm",
        ".mMYyYnnnnnLlwnNnwLlrcRFEfGgYyMm",
        ".mMyYylLLLlkQnnnnnKkrcRfEfGgYyMm",
        ".mMYyYlllllKQKkQKlllrrrgEfGgYyMm",
        ".mMyYyYyYyYlllkklyYySSSgFfGgYyMm",
        ".mMYyYyYyYyYyYyYyYyYyYygggggYyMm",
        ".mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmS",
        "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-rice-balls-thermos.png")


# ---------------------------------------------------------------------------
# 7. jp-j01-crate-mikan-stack (32x32, 2x2, Form-Class A)
#    Two stacked vivid yellow ventilated Japanese agricultural harvest plastic
#    crates (kontena) overflowing with bright orange mikan tangerines.
#    Strict Form-Class A: vertical left/right box walls, deep 8px 3/4 top rim
#    packed with glowing orange mikans + green citrus leaves!
# ---------------------------------------------------------------------------
def make_crate_mikan_stack() -> Image.Image:
    cv = PixCanvas(32, 32)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Vivid yellow agricultural plastic crate (kontena)
        "k": C("yellow", 0),     # deep crate outline / dark vent interior (#4a3020)
        "d": C("yellow", 1),     # under-rim & vent recess shadow (#7a5420)
        "y": C("yellow", 2),     # shaded yellow plastic (#aa8024)
        "Y": C("yellow", 3),     # vivid agricultural yellow (#d4ac38)
        "B": C("yellow", 4),     # bright sunlit crate yellow (#ecd060)
        "H": C("yellow", 5),     # crisp front-rim specular lip (#f8eca0)
        # Glowing orange mikan tangerines
        "o": C("orange", 1),     # dark tangerine shadow (#783420)
        "O": C("orange", 2),     # rich mikan orange (#a85420)
        "m": C("orange", 3),     # bright mikan orange (#d07a2c)
        "M": C("orange", 4),     # glowing sunlit tangerine (#e8a448)
        "Q": C("orange", 5),     # glossy mikan highlight dot (#f6cc7c)
        # Fresh green mikan leaves + tiny JA crate label
        "g": C("foliage", 1),    # dark leaf stem
        "G": C("foliage", 3),    # rich citrus leaf green
        "L": C("foliage", 5),    # bright leaf highlight
        "W": C("white", 5),      # white farm shipping sticker
        "E": C("green", 3),      # green JA stripe on sticker
    }
    rows = [
        "................................",
        ".........ooo....gL...ooo........",
        "........oMQMo.ooGLo.oMQMo.......",
        "......oomMMMoOMQMooomMMMo.......",
        "....kkBBBBBBBBBBBBBBBBBBBBkk....",
        "....kBBBoMQMoomMQMoGLoMQMBBk....",
        "....kBYymMMMoOmMMMogGmMMMyYk....",
        "....kBYomOOOoMQMoOMQMoOOOmYk....",
        "....kBYoMQMoOmMMoOmMMoMQMmYk....",
        "....kBYmMMMoGLOOooOOOoMMMOYk....",
        "....kBBHoOOogGoMQMoOOoOOHBYk....",
        "....kHHHHHHHHHHHHHHHHHHHHHHk....",
        "....kddddddddddddddddddddddk....",
        "....kBYyYYYYYkkkkkkYYYYYyYBk....",
        "....kBYydYYYYkoMMokYYYYdyYBk....",
        "....kBYyYYYYYkkkkkkYYYYYyYBk....",
        "....kBYydYkoMokoMokoMokdyYBk....",
        "....kBYydYkoOokoMokoOokdyYBk....",
        "....kBYydYkkkkkYYYkkkkkdyYBk....",
        "....kBYYYYYYYYYYYYYYYYYYYYBk....",
        "....kkkkkkkkkkkkkkkkkkkkkkkk....",
        "....kddddddddddddddddddddddk....",
        "....kBYyYYYYYkkkkkkYYYYYyYBk....",
        "....kBYydEWWYkoMMokYYYYdyYBk....",
        "....kBYydWWWYkkkkkkYYYYdyYBk....",
        "....kBYyYYYYkoMokoMokoMoyYBk....",
        "....kBYydYYYkoOokoOokoOodyBk....",
        "....kBYydYYYkkkkkkkkkkkkdyBkS...",
        "....kByyyyyyyyyyyyyyyyyyyyYkSS..",
        "....kkkkkkkkkkkkkkkkkkkkkkkkSS..",
        ".....SSSSSSSSSSSSSSSSSSSSSSSSS..",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-crate-mikan-stack.png")


# ---------------------------------------------------------------------------
# 8. jp-j01-old-tire-planter (32x16, Form-Class C)
#    Nostalgic countryside yard white-painted old tractor tire used as a
#    flower ring bursting with bright orange marigolds and pink cosmos.
# ---------------------------------------------------------------------------
def make_old_tire_planter() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # White-painted tractor tire with chunky chevron lug treads
        "t": C("coolwhite", 0),  # tire dark outline / lug recess (#5c6480)
        "d": C("coolwhite", 1),  # shaded tire sidewall (#8088a0)
        "c": C("coolwhite", 3),  # mid white paint (#c4cad6)
        "C": C("white", 5),      # chalky white paint (#f2eeea)
        "W": C("white", 6),      # sunlit top tread rib (#fcfaf4)
        "e": C("earth", 1),      # slight garden soil weathering at base
        # Lush leaves & soil inside tire
        "u": C("soil", 0),       # rich dark potting soil
        "g": C("foliage", 1),    # deep foliage shadow
        "G": C("foliage", 3),    # mid marigold leaf green
        "L": C("foliage", 4),    # bright summer leaf
        "l": C("foliage", 5),    # sunlit leaf tip
        # Bright orange & golden marigolds
        "r": C("red", 3),        # warm marigold core
        "o": C("orange", 2),     # deep marigold petal
        "O": C("orange", 4),     # vivid orange marigold
        "Y": C("yellow", 4),     # golden marigold / flower center
        "Q": C("yellow", 5),     # bright yellow petal tip
        # Airy pink & white cosmos blossoms
        "P": C("pink", 4),       # soft pink cosmos petal
        "K": C("pink", 5),       # pale pink petal highlight
    }
    rows = [
        "...........PKP......PKP.........",
        "......PKP..PYP..WW..PYP.........",
        "......PYP..gLg.WYW..gLg.PKP.....",
        ".....gGLgGoOQOgGgGgoOQOgPYP.....",
        "....oOQOgoOrQOgLglGoOrQOgGLg....",
        "...goOrQOgGoooGLQYQgoooGoOQOg...",
        "..tWCGoooGLQYQglYrYlGoQOoOrQOct.",
        ".tWCWugGgGlYrYlgLQLgGQrQogooWCWt",
        ".tCWcugLglGoQOoGgGggGoQOoGgucWCt",
        "tdWCcCtCCtCWCCWCtCCWCtCCWCtCcCdt",
        "tdcCtdcCCtdcCCtdcCCtdcCCtdcCCcdt",
        ".tdtdccCtdccCtdccCtdccCtdccCtdtS",
        "..tteeddteeddteeddteeddteeddttSS",
        "...SSSttttttttttttttttttttttSSS.",
        "......SSSSSSSSSSSSSSSSSSSSSS....",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-old-tire-planter.png")


# ---------------------------------------------------------------------------
# 9. jp-j01-wild-lycoris-clump (32x16, Form-Class C)
#    Dramatic Japanese autumn paddy-ridge cluster of vivid crimson spider
#    lilies (higanbana 彼岸花) blooming intensely beside a mossy field stone.
# ---------------------------------------------------------------------------
def make_wild_lycoris_clump() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Mossy paddy-ridge field stone (left)
        "k": C("stone", 0),      # dark stone outline
        "s": C("stone", 1),      # deep stone shadow
        "a": C("stone", 2),      # mid-dark grey stone
        "A": C("stone", 3),      # sunlit field stone
        "B": C("stone", 4),      # top stone highlight
        "m": C("moss", 1),       # dark moss
        "M": C("moss", 3),       # rich paddy moss
        "n": C("moss", 4),       # sunlit moss cap
        # Spider lily (higanbana) stems & basal grass blades
        "d": C("foliage", 0),    # dark grass/stem base
        "g": C("foliage", 2),    # shaded flower stalk
        "G": C("foliage", 3),    # upright green stalk
        "L": C("foliage", 4),    # sunlit green stalk
        # Vivid crimson spider lily fireworks umbels + connected arcing stamens!
        "c": C("maple", 2),      # deep crimson umbel core (#701c2c)
        "C": C("red", 2),        # rich crimson petal (#8e2a30)
        "R": C("red", 3),        # vivid scarlet higanbana (#b84434)
        "F": C("red", 4),        # glowing vermilion petal/stamen (#d86a44)
        "H": C("red", 5),        # delicate bright salmon-red stamen tip (#ee9a6a)
    }
    rows = [
        "................HF.FH...........",
        "..........HF.FH.FRCRF..HF.FH....",
        ".........HFRCRFFcCRCcFFRCRCFH...",
        "........FCRcCRCcFcGcFFcCRCcRF...",
        ".........cCcRGc.HFGLH..cGRcC....",
        "..........G.LgFRCRCL....LG......",
        "..........G.LgFcCRCcF...LG......",
        "...kmmnnk.G.Lg..cGLc..d.LG..d...",
        "..kmMnnBAkG.Lg.d.GL..dG.LG.dG...",
        ".kmMmBBAaakdLgdG.GL.dGG.LGdGd...",
        ".ksaaAAaaskdGgGGdGLdGGGdGGGG....",
        ".kssaaaaaskdGdGGdGLdGGGdGGGGd...",
        "..ksssssskkddGGGddGddGGddGGddS..",
        "..SSkkkkkkSSdddddddddddddddddSS.",
        "....SSSSSSSSSSSSSSSSSSSSSSSSSS..",
        "................................",
    ]
    cv.grid(0, 0, rows, L)
    return cv.save(PIECES_DIR / "jp-j01-wild-lycoris-clump.png")


# ---------------------------------------------------------------------------
# 10. jp-j01-farm-cat-nap-straw (32x16, Form-Class C)
#     Peaceful rural Japan vignette: plump calico cat (mikeneko) curled asleep
#     atop a sunlit golden straw bundle beside a small terracotta pot.
# ---------------------------------------------------------------------------
def make_farm_cat_nap_straw() -> Image.Image:
    cv = PixCanvas(32, 16)
    L = {
        "S": C("kuro", 1),       # contact shadow
        # Sunlit golden straw bundle (wara)
        "b": C("straw", 0),      # dark straw outline
        "s": C("straw", 1),      # shaded straw under-bundle
        "w": C("straw", 2),      # mid golden straw
        "y": C("straw", 3),      # warm golden straw
        "Y": C("straw", 4),      # bright sunlit straw
        "H": C("straw", 5),      # pale straw highlight
        "r": C("cedar", 2),      # straw rope tie band
        # Plump sleeping calico cat (mikeneko: white + ginger-orange + charcoal patches)
        "k": C("kuro", 0),       # dark outline & charcoal-black calico patch
        "K": C("kuro", 2),       # soft charcoal fur sheen
        "o": C("orange", 2),     # shaded ginger fur patch
        "O": C("orange", 4),     # bright ginger-orange calico patch
        "c": C("white", 2),      # soft white fur shadow
        "C": C("white", 4),      # mid white fur
        "W": C("white", 6),      # sunlit fluffy white fur
        "e": C("wood", 1),       # peaceful sleeping closed eye
        "p": C("pink", 3),       # tiny pink nose/ear
        "R": C("red", 3),        # red collar
        "B": C("yellow", 4),     # tiny gold collar bell!
        # Small terracotta pot with green sprout (right)
        "t": C("brick", 1),      # terracotta dark outline
        "u": C("soil", 1),       # dark pot soil
        "T": C("brick", 3),      # shaded terracotta clay
        "a": C("rooftile", 4),   # warm orange-clay body (#c67832)
        "A": C("rooftile", 5),   # sunlit terracotta rim (#e0a04c)
        "g": C("foliage", 2),    # dark plant stem
        "G": C("foliage", 4),    # fresh green leaf
        "L": C("foliage", 5),    # bright sprout leaf tip
    }
    rows = [
        "................................",
        "........kk...oo.................",
        ".......kKko.oOpo................",
        ".......kWWWWWWoook..............",
        "......kCWWWWWWOOOKkk............",
        ".....bYCeeWWpRWWWWKKk...gL..LG..",
        "...bbYYHcWWWRBWWWWKKkb...gGGg...",
        "..bYwYYHcccCWWcKKKccHYb.tAuAAt..",
        ".bYwyYrYHHHHccccccHHrYwbtAAAAAt.",
        ".bwyywryYyYYYYYYYYyYrwyybTaaaTt.",
        ".bwswwrsywyYYYYYYywyrwwsbTaaaTt.",
        "..bssssrsssssssssssrsrssbtTTTtS.",
        "..SbbbbbbbbbbbbbbbbbbbbbStttttSS",
        "...SSSSSSSSSSSSSSSSSSSSS..SSSSS.",
        "................................",
        "................................",
    ]
    # Shift down 1px so base shadow sits cleanly at y=14
    shifted = ["................................"] + rows[:-1]
    cv.grid(0, 0, shifted, L)
    return cv.save(PIECES_DIR / "jp-j01-farm-cat-nap-straw.png")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j01-harvest-baskets-jp", "2x1 (C) Bamboo Harvest Baskets", make_harvest_baskets),
    ("jp-j01-rubber-boots-hose", "2x1 (C) Farm Boots, Hat & Sickle", make_rubber_boots),
    ("jp-j01-watermelon-bucket-w", "2x1 (C) Well-Chilled Suika & Ramune", make_watermelon_bucket),
    ("jp-j01-mosquito-coil-porch", "2x1 (C) Katoributa, Uchiwa & Mugicha", make_mosquito_coil_porch),
    ("jp-j01-bug-net-cage-summer", "2x1 (C) Bug Net, Beetle Cage & Hat", make_bug_net_cage),
    ("jp-j01-rice-balls-thermos", "2x1 (C) Onigiri Mat & Retro Thermos", make_rice_balls_thermos),
    ("jp-j01-crate-mikan-stack", "2x2 (A) Stacked Yellow Mikan Crates", make_crate_mikan_stack),
    ("jp-j01-old-tire-planter", "2x1 (C) White Tire Marigold Planter", make_old_tire_planter),
    ("jp-j01-wild-lycoris-clump", "2x1 (C) Crimson Higanbana & Stone", make_wild_lycoris_clump),
    ("jp-j01-farm-cat-nap-straw", "2x1 (C) Calico Cat Napping on Straw", make_farm_cat_nap_straw),
]


def build_preview_sheet(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w = 236
    card_h = 216
    pad = 14
    header_h = 42
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + rows * (card_h + pad) + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J01 (j01_inaka_farm) / FINAL Batch j01_b10 - Rural Summer Vacation & Paddy-Ridge Vignettes (4x Nearest QA)",
        fill=(226, 230, 240, 255),
        font=font,
    )

    for idx, (item_id, title, img) in enumerate(rendered):
        cx = pad + (idx % cols) * (card_w + pad)
        cy = header_h + (idx // cols) * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(33, 36, 46, 255), outline=(66, 72, 88, 255))
        draw.text((cx + 8, cy + 8), f"#{idx + 1} {title}", fill=(235, 238, 245, 255), font=font)

        tx = cx + card_w - img.width - 10
        ty = cy + 24
        draw.rectangle([tx - 2, ty - 2, tx + img.width + 1, ty + img.height + 1], fill=(46, 50, 64, 255))
        sheet.alpha_composite(img, (tx, ty))

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        vp_w = max(up.width + 24, 152)
        vp_h = max(up.height + 24, 140)
        vx = cx + (card_w - vp_w) // 2
        vy = cy + 46 + (140 - vp_h) // 2

        cell = 8
        for yy in range(0, vp_h, cell):
            for xx in range(0, vp_w, cell):
                c = (42, 46, 58, 255) if ((xx // cell + yy // cell) % 2 == 0) else (36, 40, 51, 255)
                draw.rectangle([vx + xx, vy + yy, min(vx + vp_w, vx + xx + cell), min(vy + vp_h, vy + yy + cell)], fill=c)
        draw.rectangle([vx, vy, vx + vp_w, vy + vp_h], outline=(58, 64, 80, 255))

        sx = vx + (vp_w - up.width) // 2
        sy = vy + (vp_h - up.height) // 2
        sheet.alpha_composite(up, (sx, sy))

        draw.text(
            (cx + 8, cy + card_h - 18),
            f"{item_id} ({img.width}x{img.height}px)",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, title, fn in ITEMS:
        img = fn()
        rendered.append((item_id, title, img))
        print(f"OK {item_id}.png ({img.width}x{img.height})")
    build_preview_sheet(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
