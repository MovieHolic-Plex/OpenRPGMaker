#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b08 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually hand-crafted with bespoke 3/4 top-down orthographic
pixel geometry and zero shared box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b08_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def paint_grid(
        self,
        rows: list[str],
        legend: dict[str, tuple[int, int, int, int]],
        x0: int = 0,
        y0: int = 0,
    ) -> None:
        assert len(rows) == self.h - y0, f"Expected {self.h - y0} rows, got {len(rows)}"
        for dy, row in enumerate(rows):
            assert len(row) == self.w - x0, f"Row {dy} len {len(row)} != {self.w - x0}: {row!r}"
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                self.set(x0 + dx, y0 + dy, legend[ch])

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# Shared rich palm palette legend for bespoke hand-pixeled palm sprites
PALM_LEGEND: dict[str, tuple[int, int, int, int]] = {
    "S": P["kuro"][0],       # ground contact shadow
    "0": P["darkwood"][0],   # dark bark / coconut shadow outline
    "1": P["wood"][1],       # bark deep shadow
    "2": P["wood"][2],       # bark ring groove / mid-dark
    "3": P["wood"][3],       # bark mid
    "4": P["wood"][4],       # bark lit
    "5": P["cedar"][4],      # bark upper-left warm light
    "6": P["cedar"][5],      # bark bright sun highlight
    "c": P["cha"][1],        # coconut dark shadow
    "C": P["cha"][3],        # coconut mid brown
    "o": P["cha"][5],        # coconut warm golden brown
    "O": P["orange"][4],     # coconut bright highlight
    "F": P["foliage"][0],    # deepest canopy outline / under-shadow
    "f": P["foliage"][1],    # deep canopy shadow
    "t": P["foliage"][2],    # dark teal back frond
    "T": P["foliage"][3],    # mid teal back frond
    "e": P["foliage"][4],    # emerald teal leaf
    "E": P["foliage"][5],    # bright turquoise-green leaf accent
    "g": P["green"][1],      # dark palm green
    "G": P["green"][2],      # mid palm green
    "L": P["green"][3],      # lush lit palm green
    "Y": P["green"][4],      # sunlit upper frond green
    "W": P["green"][5],      # brightest sunlit frond ridge
    "y": P["yellow"][4],     # warm sunlit midrib / heart
    "m": P["moss"][1],       # root moss dark
    "M": P["moss"][3],       # root moss lit
}


# ---------------------------------------------------------------------------
# 1. pi-palm-lean (32x48) — Leaning coconut palm tree bending toward the sea
# ---------------------------------------------------------------------------
def draw_pi_palm_lean() -> None:
    c = Canvas(32, 48)
    rows = [
        "................................",
        "................................",
        "...........gYYWWYg....gYWWYg....",
        ".........gYYWWWWWYG..gYWWWWYG...",
        "........gYWWYLLLYWWYgGYWWYLLYG..",
        ".......gYWYLGgtfgLWWYGYWLGgtLYg.",
        "......gYWLgtF..ftgLWWYWWgtFftLYF",
        ".....gYLgtF..gYYLggYWyyWgf..fgLF",
        ".....GLtF..gYYWWWYgLWyWYLg...fGF",
        ".....gf..gYYWWyyWWYYWyWWWYg...FF",
        "........gYWWLGGGGLLWWyLLWWWYg...",
        "......gYYWLgtfffftgLWygtGLWWWYg.",
        ".....gYWLgtF..fttf.fLyf.ftGLWWYF",
        "....gYWGtF...ftTTtf0oO0C..ftGLWF",
        "....GLgtF...fTTttFfCoOcO0g..ftLF",
        "....Ggf.....fTtfFF.0cCOo0Lg..fgF",
        "....fF......ftf...gYL0c0GYLg..fF",
        ".................gYWWL21GLWYg...",
        "................gYWLGf530fGLYg..",
        "...............gYWLf.16420.fGLF.",
        "...............GLgf..15420..fgLF",
        "...............gf...123210...fGF",
        "....................165420....FF",
        "...................1564310......",
        "...................123210.......",
        "..................1564320.......",
        ".................15654210.......",
        ".................1232210........",
        "................15643210........",
        "...............15654310.........",
        "...............1232210..........",
        "..............15643210..........",
        ".............15654310...........",
        ".............1232210............",
        "............15643210............",
        "...........15654320.............",
        "...........1233210..............",
        "..........15644310..............",
        ".........156543210..............",
        ".........12332210...............",
        "........156443210...............",
        ".......1554433210...............",
        "......mM23322110................",
        ".....mM1544332110SSSS...........",
        ".....1245432232110SSSSSS........",
        "....01232100121100SSSSSSS.......",
        ".....SSSSS000000SSSSSSSS........",
        ".......SSSSSSSSSSSSSS...........",
    ]
    c.paint_grid(rows, PALM_LEGEND)
    c.save("pi-palm-lean")


# ---------------------------------------------------------------------------
# 2. pi-palm-pair (32x48) — Twin coconut palm trees from one clump
# ---------------------------------------------------------------------------
def draw_pi_palm_pair() -> None:
    c = Canvas(32, 48)
    rows = [
        "................................",
        "................................",
        ".....gYWWYg...gYWWYg............",
        "...gYYWWWWYG.gYWWWWYG...........",
        "..gYWWYLLWWYGYWWYLLWYG..........",
        ".gYWYLgtfgLWYWWLgtfgLYg.........",
        ".GWLgtF..fgLWyWLgf.ftLYF........",
        ".GLtF..gYYWWyyyWWYYg.fGF........",
        ".gf..gYYWWLLGygLLWWWYgFF........",
        "...gYYWLgtfftLyfttGLWWYg........",
        "..gYWLgtF.fT0oO0cF.ftGLYF.......",
        ".gYWGtF...fFCoOcO0...ftLFgYWWYg.",
        ".GLgtF....FF0cCOc0g...fGgYWWWWYG",
        ".gf........gYL320LYg..gYYWWLLWWY",
        "..........gYWL540LWYgGYWWLgtfgLW",
        ".........gYWG1640fGLYYWyyWLgf.fL",
        ".........GLf.1220.fGLWWyWWWYg..F",
        ".........fF.15640..fgLWyLLWWWYg.",
        "............15430..gYWWygtGLWWYF",
        "............12310.gYWL0oO0ftGLWF",
        "............16530.GLgtCoOc0.ftLF",
        "...........156420.gf.g0c10Lg..fF",
        "...........123210...gYWL42GLYg..",
        "...........165420..gYWG1530GLYF.",
        "...........154310..GLf.15410fLF.",
        "...........123210..fF..12210.fF.",
        "...........165420......15420....",
        "...........154310.....156410....",
        "...........123210.....123210....",
        "...........165420.....154310....",
        "...........154320....1564210....",
        "...........123210....123210.....",
        "...........1654210...154310.....",
        "...........1554310..1564210.....",
        "...........1233210..123210......",
        "............165420..154310......",
        "............154320.1554210......",
        "............123210.123210.......",
        "............1654210154310.......",
        "............1554320154210.......",
        "............123321023210........",
        "............155432145310........",
        "...........mM45432254310........",
        "..........mM233221232210.0oO0...",
        ".........0134543213432110CoOc0SS",
        ".........0122321001221100S000SSS",
        "..........SSSS00000000SSSSSSSSS.",
        "............SSSSSSSSSSSSSSSS....",
    ]
    c.paint_grid(rows, PALM_LEGEND)
    c.save("pi-palm-pair")


# ---------------------------------------------------------------------------
# 3. pi-palm-stump (16x16) — Cut palm tree stump with ringed bark & flat sawn top
# ---------------------------------------------------------------------------
def draw_pi_palm_stump() -> None:
    c = Canvas(16, 16)
    legend = {
        "S": P["kuro"][0],       # ground shadow
        "0": P["darkwood"][0],   # deepest bark outline
        "1": P["wood"][1],       # dark bark shadow
        "2": P["wood"][2],       # bark ring groove / top rim
        "3": P["wood"][3],       # bark mid-dark
        "4": P["wood"][4],       # bark mid-lit
        "5": P["cedar"][4],      # bark highlight
        "6": P["cedar"][5],      # brightest bark ridge
        "c": P["cha"][4],        # sawn heartwood core ring
        "d": P["yellow"][3],     # sawn heartwood mid ring
        "e": P["cream"][4],      # sawn heartwood light
        "f": P["cream"][5],      # sawn top highlight
        "m": P["moss"][1],       # root moss dark
        "M": P["moss"][3],       # root moss lit
    }
    rows = [
        "................",
        "................",
        "....22222222....",
        "...2ffefffed2...",
        "..2feddccddef1..",
        "..2edcfefcded1..",
        "..12efddddfe20..",
        "...12222222110..",
        "...16544332210..",
        "...15432221110..",
        "...16544332210..",
        "..154322111210..",
        "..1654332232110.",
        ".0mM3210012110SS",
        "..0000SSSS000SSS",
        "...SSSSSSSSSSS..",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-palm-stump")


# ---------------------------------------------------------------------------
# 4. pi-palm-young (16x32) — Young short palm tree (1x2 tiles)
# ---------------------------------------------------------------------------
def draw_pi_palm_young() -> None:
    c = Canvas(16, 32)
    rows = [
        "................",
        "................",
        ".......gYg......",
        "......gYWYg.....",
        "...gYYgYWYgYYg..",
        "..gYWWYYWYYWWYg.",
        ".gYWLgtGWgtGLWYg",
        ".GWgtF.GWg.ftLWY",
        ".GLf.gYYyYYg.fGL",
        ".fF.gYWWyWWYg.fF",
        "...gYWLgygLWYg..",
        "..gYWGtfyftGLYF.",
        "..GLgtFgLgftGLWF",
        "..Ggf.gL5Lg.ftLF",
        "..fF..gf64fg.fGF",
        ".......15420..FF",
        ".......12310....",
        ".......16530....",
        ".......15420....",
        "......123210....",
        "......165420....",
        "......154310....",
        ".....1232210....",
        ".....1654310....",
        "....0c5432c0....",
        "...0oOc23CoO0...",
        "...0CoOCcCOc0SS.",
        "..mM0cCCCCc0SSS.",
        "...00000000SSSS.",
        "....SSSSSSSSSS..",
        "................",
        "................",
    ]
    c.paint_grid(rows, PALM_LEGEND)
    c.save("pi-palm-young")


# ---------------------------------------------------------------------------
# 5. pi-pier-post (16x16) — Thick round wooden pier post with sawn top & rope
# ---------------------------------------------------------------------------
def draw_pi_pier_post() -> None:
    c = Canvas(16, 16)
    legend = {
        "S": P["kuro"][0],       # ground shadow
        "0": P["darkwood"][0],   # dark timber outline
        "1": P["wood"][1],       # timber shadow
        "2": P["wood"][2],       # timber mid-dark / rim
        "3": P["floorwood"][2],  # timber mid
        "4": P["floorwood"][3],  # timber lit
        "5": P["floorwood"][4],  # timber bright
        "c": P["cedar"][4],      # end-grain ring dark
        "d": P["cedar"][5],      # end-grain mid
        "e": P["cream"][4],      # end-grain light
        "f": P["cream"][5],      # end-grain highlight
        "r": P["yellow"][0],     # rope dark groove / outline
        "R": P["yellow"][1],     # rope shadow
        "a": P["yellow"][2],     # rope mid tan
        "A": P["yellow"][3],     # rope lit golden
        "H": P["yellow"][4],     # rope bright highlight
        "m": P["moss"][0],       # damp waterline dark
        "M": P["moss"][2],       # damp waterline moss
    }
    rows = [
        "................",
        "....22222222....",
        "...2ffeddeff2...",
        "...2edccdcde1...",
        "...12edffde20...",
        "....122222210...",
        "....155443210...",
        "...rHHAaARrr0...",
        "...rrRHAaARr0...",
        "...rHHAaARrr0...",
        "..rARrHAAaRr0...",
        ".rHA1rrRaaRr0...",
        ".rRr154432210...",
        ".0rr1M3MM21m0SS.",
        "..SS0mmmmmm0SSS.",
        "....SSSSSSSSSS..",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-pier-post")


# ---------------------------------------------------------------------------
# 6. pi-porthole (16x16) — Round brass ship porthole with rivets, sea & sky
# ---------------------------------------------------------------------------
def draw_pi_porthole() -> None:
    c = Canvas(16, 16)
    legend = {
        "S": P["darkwood"][0],   # cast shadow on cabin timber wall
        "0": P["cha"][1],        # deep bronze outline / recessed barrel
        "1": P["cha"][2],        # shaded bronze
        "2": P["rooftile"][4],   # antique brass mid
        "3": P["rooftile"][5],   # warm polished brass
        "4": P["orange"][5],     # bright upper-left brass bevel
        "5": P["rooftile"][6],   # specular brass rivet / rim gleam
        "k": P["glass"][5],      # sky blue
        "K": P["glass"][6],      # horizon sky light
        "W": P["white"][6],      # white cloud / glass gleam
        "t": P["teal"][3],       # turquoise sea
        "T": P["teal"][4],       # sunlit wave crest
        "b": P["blue"][2],       # deep ocean blue
        "B": P["blue"][3],       # mid ocean blue
    }
    rows = [
        "................",
        ".....000000.....",
        "...0045443500...",
        "..044300003320..",
        "..053000000021S.",
        ".0430kWWKkkK020S",
        "03220KkWkkkk021S",
        "05220TTTttTT0540",
        "01120BBtWTbB0320",
        ".0230bbbbbbb010S",
        "..0520bbbbb021S.",
        "..032200000120S.",
        "...0025221510SS.",
        ".....0000000SS..",
        "......SSSSSSS...",
        "................",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-porthole")


# ---------------------------------------------------------------------------
# 7. pi-pot-rack (16x16) — Iron wall rail with frying pan, ladle & copper pot
# ---------------------------------------------------------------------------
def draw_pi_pot_rack() -> None:
    c = Canvas(16, 16)
    legend = {
        "S": P["darkwood"][0],   # shadow cast on galley wall
        "0": P["kuro"][0],       # darkest cast-iron outline
        "1": P["steel"][0],      # cast-iron dark interior
        "2": P["steel"][1],      # cast-iron mid-dark
        "3": P["steel"][2],      # iron rail / skillet rim
        "4": P["steel"][3],      # iron lit
        "5": P["steel"][4],      # hook / ladle stem mid
        "6": P["steel"][6],      # silver ladle highlight
        "c": P["brick"][1],      # copper pot dark outline
        "C": P["aka"][3],        # copper shadow
        "p": P["aka"][4],        # copper mid
        "P": P["aka"][5],        # copper bright
        "H": P["aka"][6],        # copper highlight
        "G": P["orange"][5],     # copper specular gleam
    }
    rows = [
        "................",
        ".040........040.",
        ".25445445445452S",
        ".02SS5SS5SS5S20S",
        "...040..6..050..",
        "...030..5.c0S0c.",
        "...030..6.cGHPc.",
        "..04320.5.c010cS",
        ".04211206cGHPpCS",
        ".03112205cGHPpCS",
        ".03122106cHPpCCS",
        "..02210S65cPpCcS",
        "...000S0640cccSS",
        "....SSS.00SSSS..",
        ".........SS.....",
        "................",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-pot-rack")


# ---------------------------------------------------------------------------
# 8. pi-rock-large (32x32) — Large mossy coastal boulder cluster (2x2 tiles)
# ---------------------------------------------------------------------------
def draw_pi_rock_large() -> None:
    c = Canvas(32, 32)
    legend = {
        "S": P["kuro"][0],       # grounded contact shadow / deep fissure
        "0": P["stone"][0],      # dark rock outline
        "1": P["stone"][1],      # steep shaded cliff face
        "2": P["stone"][2],      # mid-dark rock plane
        "3": P["stone"][3],      # mid rock facet
        "4": P["stone"][4],      # lit upper rock plane
        "5": P["stone"][5],      # sunlit 3/4 top table
        "6": P["stone"][6],      # crisp chiseled ridge highlight
        "w": P["cream"][3],      # warm salt-bleached limestone crest
        "m": P["moss"][0],       # moss deep shadow
        "M": P["moss"][1],       # dark coastal moss
        "g": P["moss"][2],       # mid coastal moss
        "G": P["midori"][4],     # lush green moss
        "L": P["midori"][5],     # sunlit moss cluster
    }
    rows = [
        "................................",
        "................................",
        "................................",
        "..........000000000.............",
        "........00gLLG5566500...........",
        ".......0gLLGG56www65400.........",
        "......0MGGgg4566w6655430........",
        ".....0mMgg445555555544320.......",
        "....00mg445566665544332210......",
        "....0455566ww66543222332110.....",
        "...0456666555433221123321000....",
        "...05544333222211101222210gLG00.",
        "...0332222333221101344432gLLG540",
        "..00222112232211034566654MGG5653",
        "..03432111222110456www654mMg5653",
        ".0456542101111045666665432345542",
        ".056w65420gL40045544443322234322",
        ".05666543gLLG5434332223321123221",
        ".04443322MGG56533222122221012211",
        ".03322211mMg56542221112211012211",
        ".0222111123445432211012211011110",
        ".0221101123333222110011110011100",
        ".02110001222221111001221100010SS",
        ".0111000112221111001221100S00SSS",
        "..01110001111110000111100SSSSS..",
        "..00110000111100SS000000SSSS....",
        "...000000000000SSSSSSSSSSS......",
        "....SSSSSSSSSSSSSSSSSSSS........",
        "......SSSSSSSSSSSSSSSS..........",
        "................................",
        "................................",
        "................................",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-rock-large")


# ---------------------------------------------------------------------------
# 9. pi-rock-pillar (16x32) — Broken natural cave rock column (flat rough 3/4 top)
# ---------------------------------------------------------------------------
def draw_pi_rock_pillar() -> None:
    c = Canvas(16, 32)
    legend = {
        "S": P["kuro"][0],       # cave floor shadow
        "0": P["stone"][0],      # dark rock outline
        "1": P["stone"][1],      # shaded right/under rock face
        "2": P["stone"][2],      # mid-dark strata
        "3": P["stone"][3],      # mid rock shaft
        "4": P["stone"][4],      # lit rock shaft / top plane
        "5": P["stone"][5],      # bright rough top cut face
        "6": P["stone"][6],      # sharp fractured front rim
        "i": P["ibushi"][2],     # tilted sedimentary groove
        "I": P["ibushi"][4],     # warm cave limestone band
        "w": P["ibushi"][6],     # pale calcite highlight on top
        "m": P["moss"][1],       # damp cave moss dark
        "M": P["moss"][2],       # damp cave moss lit
    }
    rows = [
        "................",
        "................",
        "....00000000....",
        "..004566554300..",
        ".0456ww65w54420.",
        ".05654345654310.",
        ".05545665565410.",
        "..046666665420..",
        "..012222221110..",
        "..034433221110..",
        "..04543322210...",
        "...03i2211210...",
        "...04I432i110...",
        "...0454332110...",
        "...0343221110...",
        "...02i321110....",
        "...034I32i10....",
        "...0454322110...",
        "...0343221110...",
        "..034432i12110..",
        "..0454332i2110..",
        "..03I432211110..",
        "..045433222110..",
        ".03454321134210.",
        ".0mM43221245310.",
        "04m3321113432110",
        "054322110232110S",
        "03221110012110SS",
        ".001100000000SSS",
        "..000SSSSSSSSSS.",
        "...SSSSSSSSSSS..",
        "................",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-rock-pillar")


# ---------------------------------------------------------------------------
# 10. pi-rock-small (16x16) — Small coastal boulder
# ---------------------------------------------------------------------------
def draw_pi_rock_small() -> None:
    c = Canvas(16, 16)
    legend = {
        "S": P["kuro"][0],       # contact shadow
        "0": P["stone"][0],      # dark rock outline
        "1": P["stone"][1],      # shaded steep front face
        "2": P["stone"][2],      # mid-dark front facet
        "3": P["stone"][3],      # mid rock facet
        "4": P["stone"][4],      # lit upper facet
        "5": P["stone"][5],      # sunlit 3/4 top table
        "6": P["stone"][6],      # chiseled ridge highlight
        "w": P["cream"][3],      # warm salt-bleached crest
        "m": P["moss"][1],       # coastal moss shadow
        "M": P["moss"][3],       # coastal moss highlight
    }
    rows = [
        "................",
        "................",
        "................",
        ".....000000.....",
        "...00M56ww500...",
        "..0mM456665430..",
        "..0455665543210.",
        ".04565433222110.",
        ".03332221134310.",
        ".022211102453110",
        ".02211100233210S",
        "..011110012110SS",
        "...0000000000SSS",
        "....SSSSSSSSSSS.",
        "......SSSSSSS...",
        "................",
    ]
    c.paint_grid(rows, legend)
    c.save("pi-rock-small")


def main() -> None:
    draw_pi_palm_lean()
    draw_pi_palm_pair()
    draw_pi_palm_stump()
    draw_pi_palm_young()
    draw_pi_pier_post()
    draw_pi_porthole()
    draw_pi_pot_rack()
    draw_pi_rock_large()
    draw_pi_rock_pillar()
    draw_pi_rock_small()
    print(f"Generated 10 bespoke sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
