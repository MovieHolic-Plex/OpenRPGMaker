#!/usr/bin/env python3
"""Bespoke gold-standard pixel art generator for sky_island-b04 (10 items).

Every sprite is individually hand-crafted pixel-by-pixel with dedicated
3/4 top-down orthographic geometry, distinct silhouettes, upper-left lighting,
grounded contact shadows, and strictly locked sky-island.json colors.
Zero generic box templates.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            v = h.lstrip("#")
            r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def paint_map(
        self,
        rows: list[str],
        palette: dict[str, tuple[int, int, int, int]],
        ox: int = 0,
        oy: int = 0,
    ) -> None:
        assert len(rows) == self.h, f"Expected {self.h} rows, got {len(rows)}"
        for dy, row in enumerate(rows):
            assert len(row) == self.w, f"Row {dy} expected len {self.w}, got {len(row)}: {row!r}"
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.put(ox + dx, oy + dy, palette[ch])

    def save(self, out_dir: Path, name: str) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        self.img.save(out_dir / f"{name}.png")


def make_flowers_a(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-flowers-a (16x16): 꽃밭(분홍·흰) — scalloped silver-emerald blossom patch with pink roses & white star-flowers."""
    c = Canvas(16, 16)
    pal = {
        "s": P["ink"][0],       # grounded contact shadow
        "0": P["foliage"][0],   # deep leaf underside
        "1": P["foliage"][1],   # dark emerald shade
        "2": P["foliage"][2],   # lower leaf cluster
        "3": P["foliage"][3],   # mid emerald leaf
        "4": P["foliage"][4],   # sunlit emerald leaf
        "5": P["foliage"][5],   # bright mint highlight leaf
        "m": P["moss"][4],      # silver-sage accent leaf
        "p": P["pink"][2],      # deep rose petal shade
        "P": P["pink"][3],      # mid pink rose petal
        "R": P["pink"][4],      # sunlit pink petal
        "L": P["pink"][5],      # pale pink highlight petal
        "w": P["coolwhite"][3], # shaded white petal
        "W": P["white"][5],     # bright white petal
        "B": P["white"][6],     # pure white blossom gleam
        "g": P["orange"][4],    # warm golden pollen center
        "y": P["yellow"][5],    # bright stamen dot
        "a": P["glass"][5],     # luminous sky-aether blossom center
    }
    rows = [
        "................",
        "................",
        "....LR.....WB...",
        "...LygP4.3wBaW..",
        "..54pPR3543wW34.",
        ".45m34345m323LR.",
        "..34WB343234LygP",
        ".35wBaW34RLP3pP2",
        ".234wW323Rgp2321",
        "3423234523p2WB20",
        ".12LP324321wBaW0",
        ".01PgR212102wW1s",
        "..01p210110010ss",
        "...s00100s000ss.",
        ".....ssssssss...",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def make_flowers_b(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-flowers-b (16x16): 꽃밭(노랑·파랑) — organic sky-meadow wildflower tuft with golden sun-cups & nodding azure bluebells."""
    c = Canvas(16, 16)
    pal = {
        "s": P["ink"][0],       # contact shadow
        "0": P["green"][0],     # deep grass base
        "1": P["green"][1],     # shaded grass stalk
        "2": P["green"][2],     # mid leaf blade
        "3": P["green"][3],     # sunlit meadow leaf
        "4": P["green"][4],     # bright blade tip
        "m": P["midori"][5],    # sage-olive leaf highlight
        "t": P["foliage"][3],   # rich teal-green stem
        "b": P["blue"][2],      # deep azure bell base
        "B": P["blue"][3],      # mid azure petal
        "C": P["blue"][4],      # bright sky-blue petal
        "A": P["glass"][5],     # luminous cyan-sky bell tip
        "G": P["glass"][6],     # pale ice-cyan gleam
        "o": P["orange"][2],    # amber cup base
        "O": P["orange"][4],    # golden marigold petal
        "Y": P["orange"][5],    # bright sun-gold petal
        "H": P["yellow"][5],    # pale cream-gold highlight
    }
    rows = [
        "................",
        "..........CG....",
        "...HY...4BCAC...",
        "..YHOY.43.bB2...",
        "..3oo24m321t34..",
        ".4m323t234223CG.",
        ".32BCG232HY2BCAC",
        "..2CACB2YHOY2bB1",
        ".342b23t2oo23121",
        "23123HY2321BCG10",
        ".121YHO212BCAC10",
        ".0112o21210bB10s",
        "..001121010010ss",
        "...ss00100000ss.",
        ".....ssssssss...",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def make_globe(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-globe (16x16): 지구본 — celestial & sky-continent astrolabe globe in tilted gilded-brass meridian cradle."""
    c = Canvas(16, 16)
    pal = {
        "s": P["ink"][0],       # contact shadow
        "d": P["cha"][1],       # dark mahogany base outline
        "w": P["cha"][3],       # mahogany mid
        "W": P["cha"][5],       # warm cedar base highlight
        "b": P["orange"][1],    # deep bronze meridian shadow
        "B": P["orange"][3],    # mid gilded brass
        "G": P["orange"][4],    # bright gilded brass
        "Y": P["yellow"][5],    # specular brass gleam
        "n": P["navy"][0],      # deep abyssal ocean core shadow
        "N": P["blue"][1],      # shaded ocean
        "u": P["blue"][2],      # mid sky-sea
        "U": P["blue"][3],      # lit azure sea
        "c": P["glass"][4],     # cyan shoal / sky current
        "C": P["glass"][6],     # bright specular globe highlight
        "l": P["midori"][4],    # shaded island continent
        "L": P["midori"][6],    # sunlit floating continent
        "i": P["cream"][5],     # cloud swirl / alabaster landmass
    }
    rows = [
        "................",
        ".........YG.....",
        "......YGGGGb....",
        "....UUCCUcUGGb..",
        "...UCcLLiLUuNGb.",
        "...UcLLLuULunGb.",
        "...UuullUuNlnGb.",
        "...NuUuLLNnnBGb.",
        "....NNnNlnnnGb..",
        ".....bGBnnnGB...",
        "......bGGGGb....",
        ".......dGBd.....",
        ".....dWGYYGBd...",
        "....dWGBwwBBbd..",
        "....sddddddddss.",
        "......ssssssss..",
    ]
    c.paint_map(rows, pal)
    return c


def make_hammock(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-hammock (32x16): 그물 침대 — slung woven sky-linen hammock between two brass-capped airship stanchions."""
    c = Canvas(32, 16)
    pal = {
        "s": P["ink"][0],       # deck shadow (proves suspended air gap!)
        "k": P["kuro"][1],      # soft deck cast shadow
        "d": P["wood"][0],      # dark post outline
        "w": P["cha"][2],       # shaded cedar post
        "W": P["cha"][4],       # mid cedar post
        "C": P["cha"][6],       # lit cedar post & spreader bar
        "b": P["orange"][2],    # shaded brass
        "B": P["orange"][4],    # gilded brass fitting
        "Y": P["yellow"][5],    # brass finial highlight
        "m": P["coolwhite"][2], # shaded alabaster deck flange
        "M": P["coolwhite"][5], # lit alabaster deck flange
        "r": P["straw"][2],     # shaded hemp suspension rope
        "R": P["straw"][4],     # lit taut hemp rope & net mesh
        "H": P["straw"][5],     # bright rope highlight
        "c": P["cream"][2],     # concave canvas fold shadow
        "v": P["cream"][4],     # mid ivory canvas sleeping plane
        "V": P["cream"][5],     # sunlit ivory canvas sleeping plane
        "I": P["white"][6],     # crisp pillow & linen highlight
        "u": P["blue"][1],      # shaded navy hammock underside
        "U": P["blue"][3],      # mid azure trim / bolster pillow
        "A": P["blue"][5],      # bright sky-blue pillow top
    }
    rows = [
        "................................",
        "..YB.......................YB...",
        ".YBBb.....................YBBb..",
        ".dCWd.....................dCWd..",
        ".dCWBBH.................HBBWCd..",
        ".dCWdRHRdCIIAAVVVVVUUUCdRHRdCd..",
        ".dCWd.rRCIIAUUVVcVvUUACRr.dWCd..",
        ".dCWd..rCwUUvVVvVcVvUUCr..dWCd..",
        ".dCWd...dwBBBBvVVVvBBBwd..dWCd..",
        ".dCWd.....ruUUBBBBBBUur...dWCd..",
        ".dCWd......uUuRuRuRuUu....dWCd..",
        ".dCWd.......rRurRurRr.....dWCd..",
        ".mMMm.....................mMMm..",
        "dMMmmb...................dMMmmb.",
        "sddddss..skkkkkkkkkkkkks.sddddss",
        "..........sssssssssssss.........",
    ]
    c.paint_map(rows, pal)
    return c


def make_haybale(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-haybale (16x16): 건초 더미 — unified golden sky-meadow bound hay bale with 5px 3/4 straw top plane, twine straps & side wisps."""
    c = Canvas(16, 16)
    pal = {
        "s": P["ink"][0],       # grounded contact shadow
        "d": P["cha"][1],       # deep base crevice outline
        "t": P["cedar"][1],     # shaded twine cord (front)
        "T": P["cedar"][3],     # lit hemp twine cord (top)
        "c": P["cha"][3],       # shaded amber straw stalk
        "C": P["cha"][5],       # warm honey straw midtone
        "o": P["orange"][3],    # deep golden straw front
        "O": P["orange"][4],    # rich sun-dried golden hay
        "G": P["orange"][5],    # bright golden hay top
        "w": P["straw"][4],     # dry pale-gold straw wisp
        "Y": P["yellow"][4],    # sunlit straw top stalk
        "H": P["yellow"][5],    # bright sunlit top edge highlight
    }
    rows = [
        "................",
        "................",
        "......Yw..GY....",
        "..GYHHYGHYGGHY..",
        ".GHYOGYTYOHGYTOY",
        "wGYOGHYTGHYOGTGO",
        ".YOGYOGTYOGYOTGC",
        ".HHHHHHTHHHHHTHY",
        "wCOOGoCtCOOGoTCo",
        ".OCoCoCtoCOooTCo",
        "wCoCooCtcOCocTco",
        ".coCcoCtcoccotcd",
        "ydcoocctdcocctdd",
        "..dddddsdddddsds",
        "...ssssssssssss.",
        "................",
    ]
    pal["y"] = P["yellow"][3]
    c.paint_map(rows, pal)
    return c


def make_hearth(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-hearth (32x32): 무쇠 난로(불) — heavy cast-iron & brass hearth stove with cylindrical 4px-ellipse iron flue,
    8px deep 3/4 stove top deck with dual elliptical burner lids, roaring fire behind iron grate, and stone plinth."""
    c = Canvas(32, 32)
    pal = {
        "s": P["ink"][0],       # floor contact shadow
        "0": P["kuro"][0],      # deepest flue / under-eave / firebox void
        "1": P["kuro"][1],      # dark cast-iron outline
        "2": P["kuro"][2],      # shaded cast-iron body
        "3": P["kuro"][3],      # mid cast-iron plate
        "4": P["kuro"][4],      # lit cast-iron top deck
        "5": P["kuro"][5],      # specular blue-steel edge highlight
        "6": P["steel"][5],     # bright steel rim glint
        "b": P["orange"][1],    # dark bronze trim
        "B": P["orange"][3],    # mid gilded brass rail/rivet
        "G": P["orange"][4],    # bright brass trim & firelight bounce
        "Y": P["yellow"][5],    # incandescent flame core & brass glint
        "W": P["white"][6],     # white-hot flame heart
        "r": P["red"][1],       # dark firebrick back wall
        "R": P["red"][3],       # glowing red ember & outer flame
        "F": P["orange"][5],    # roaring bright orange flame
        "l": P["darkwood"][1],  # charred firewood log
        "p": P["stone"][1],     # dark hearth stone border
        "P": P["stone"][3],     # shaded flagstone plinth
        "S": P["stone"][5],     # lit alabaster-stone hearth top
        "M": P["coolwhite"][4], # bright stone bevel
        "w": P["cha"][5],       # warm fire-lit stone glow on apron
    }
    rows = [
        ".............155441.............",
        "............16400321............",
        "............15000031............",
        "............16554431............",
        "............15433221............",
        "............1YGGBBb1............",
        "....1BBBBBBB15433221BBBBBBB1....",
        "....1G54444415433221444443B1....",
        "....1B42565241433214256523B1....",
        "....1B453G324412214453G323B1....",
        "....1B42BBB244444444233323B1....",
        "....1B44444444444444444433B1....",
        "....1B55444444444444444432B1....",
        "....1YGGGGGGGGGGGGGGGGGGGGB1....",
        "....100000000000000000000001....",
        ".....143211BBBBBBBBBB112211.....",
        ".....14B21rr000R00000rr2B21.....",
        ".....14321000RFFR0R00002221.....",
        ".....1432100RFYYFRFR0002221.....",
        ".....14B210RFYWWYFFFR002B21.....",
        ".....143210RFYWWYYFYR002221.....",
        ".....14321rRFFYYYYFFRrr2221.....",
        ".....14B211F1FF11FF1F112B21.....",
        ".....14321lRlRRllRRlRl12221.....",
        "....p13221BBBBBBBBBBBB12211p....",
        "...pSM13212333BGGB33221211PSp...",
        "..pSMSS111111111111111111PSSSp..",
        "..pSSSSSSwwwwGGGGGGwwwwSSSSSSp..",
        "..pMMMMMMMMwwwwGGwwwwSSSSSSPPp..",
        "..pPPPPPPPPPPbbbbbbPPPPPPPPPPp..",
        "..spppppppppppppppppppppppppps..",
        "...ssssssssssssssssssssssssss...",
    ]
    c.paint_map(rows, pal)
    return c


def make_helm(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-helm (16x32): 비공정 키 — symmetrical 8-spoke mahogany & brass steering wheel on 3/4 alabaster & cyan-aether compass binnacle."""
    c = Canvas(16, 32)
    pal = {
        "s": P["ink"][0],       # deck contact shadow
        "d": P["wood"][0],      # dark mahogany wheel outline
        "w": P["cha"][2],       # shaded mahogany rim/spoke
        "W": P["cha"][4],       # mid mahogany wheel rim
        "C": P["cha"][6],       # sunlit mahogany rim & spoke
        "b": P["orange"][2],    # shaded bronze
        "y": P["orange"][3],    # mid gilded brass ferrule
        "B": P["orange"][4],    # gilded brass binnacle & hub
        "Y": P["yellow"][5],    # bright brass gleam
        "a": P["glass"][3],     # deep cyan compass glass
        "A": P["glass"][5],     # glowing sky-aether compass dome
        "I": P["white"][6],     # compass specular & alabaster highlight
        "m": P["coolwhite"][2], # shaded alabaster pedestal
        "M": P["coolwhite"][4], # mid alabaster column
        "L": P["white"][5],     # lit alabaster plinth top
        "p": P["stone"][1],     # dark plinth base edge
        "P": P["stone"][3],     # shaded stone plinth skirt
    }
    rows = [
        "................",
        "................",
        "................",
        "................",
        ".....bYBBYb.....",
        "....bBIAaABb....",
        "....bBAaaABb....",
        "....bYBBBBYb....",
        "......dYBbd.....",
        "..Yb..dCWd..By..",
        "..dCCddCWddWWd..",
        "...dCCCWWWWwd...",
        "...dCw.CW.wWd...",
        "..dCW..CW..WWd..",
        "YCCCw.YBBb.wWWWb",
        "bCCWWBYAAYBWwwwb",
        ".ddWw.bBBb.wWdd.",
        "..dWW..CW..WWd..",
        "...dWw.CW.wWd...",
        "...dwWWWWWWwd...",
        "..dWwdmCWmdwWd..",
        "..yb.mMMMWm..by.",
        ".....mMMMMm.....",
        ".....mLMMMm.....",
        ".....bYBBYb.....",
        "....pILLMMMp....",
        "...pILLMMMmmP...",
        "...pYBmmBBmmP...",
        "...pPPPppppPP...",
        "...sppppppppps..",
        "....ssssssssss..",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def make_incense(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-incense (16x16): 향로 — rounded winged alabaster & gilded-brass tripod censer with 3/4 elliptical lid & curling aether smoke."""
    c = Canvas(16, 16)
    pal = {
        "s": P["ink"][0],       # contact shadow
        "q": P["glass"][5],     # luminous cyan-aether smoke & ember
        "Q": P["glass"][6],     # pale ice-silver smoke wisp
        "h": P["coolwhite"][4], # soft silver-white smoke mist
        "d": P["cha"][1],       # dark bronze outline & pierced vent
        "b": P["orange"][2],    # shaded bronze leg/handle
        "g": P["orange"][3],    # mid gilded brass rim
        "B": P["orange"][4],    # bright gilded brass dome & wing handle
        "Y": P["yellow"][5],    # bright gold crown highlight
        "F": P["orange"][5],    # warm glowing incense ember
        "m": P["coolwhite"][2], # shaded alabaster bowl
        "M": P["coolwhite"][4], # mid alabaster belly
        "W": P["white"][6],     # pure sunlit alabaster highlight
    }
    rows = [
        ".........Q......",
        "........Qh......",
        "......hQ........",
        ".......qQ.......",
        "........qh......",
        "......bYBYb.....",
        "..Y..bBdqdBb..B.",
        ".YBbYBdqFqdgBbBb",
        "..bBWYYYYYYgmbd.",
        "...dWWMMMMmmmd..",
        "...dBWMMMMmmBd..",
        "....dbBBggbbd...",
        "....bYd.b.dBb...",
        "....bBd...dbds..",
        "....sdsssssds...",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def make_ladder(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-ladder (16x32): 사다리 — observatory cedar & gilded-brass ladder with 3px timber rails, clean 3/4 mortised step treads & floor shadow."""
    c = Canvas(16, 32)
    pal = {
        "s": P["ink"][0],       # grounded contact shadow
        "k": P["kuro"][1],      # soft cast rung/rail floor shadow
        "0": P["wood"][0],      # deepest timber outline & under-rung shadow
        "1": P["wood"][2],      # shaded inner rail & step nosing
        "w": P["cha"][3],       # mid-dark cedar front nosing
        "W": P["cha"][5],       # rich sunlit cedar rail face
        "C": P["cha"][6],       # bright upper-left chamfer & step tread top
        "H": P["cha"][7],       # crisp sunlit step tread highlight
        "b": P["orange"][2],    # shaded brass bracket
        "B": P["orange"][4],    # gilded brass cap & tenon rivet
        "Y": P["yellow"][5],    # bright brass finial top plane
        "i": P["steel"][2],     # dark iron floor shoe
        "I": P["steel"][4],     # lit steel floor shoe bevel
    }
    rows = [
        "................",
        "...YBb....YBb...",
        "...BBb....BBb...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CBHHCCC1B1...",
        "...CWwwwww0W1...",
        "...CW1....0W1...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CBHHCCC1B1...",
        "...CWwwwww0W1...",
        "...CW1....0W1...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CBHHCCC1B1...",
        "...CWwwwww0W1...",
        "...CW1....0W1...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CBHHCCC1B1...",
        "...CWwwwww0W1...",
        "...CW1....0W1...",
        "...CW1....CW1...",
        "...CW1....CW1...",
        "...CBHHCCC1B1...",
        "...CWwwwww0W1...",
        "...0Bb....0Bb...",
        "...iIi.kk.iIiks.",
        "...ssskkkkkksss.",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def make_lamp(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """si-lamp (16x32): 선 등 — celestial sanctuary standing floor lamp with curved 3/4 brass dome, luminous aether-flame lantern & alabaster baluster base."""
    c = Canvas(16, 32)
    pal = {
        "s": P["ink"][0],       # floor contact shadow
        "d": P["cha"][1],       # dark bronze outline & mullion
        "b": P["orange"][2],    # shaded bronze facet
        "g": P["orange"][3],    # mid gilded brass
        "B": P["orange"][4],    # bright gilded brass dome & shaft
        "G": P["orange"][5],    # sunlit brass & warm glow
        "Y": P["yellow"][5],    # specular brass & flame core
        "W": P["white"][6],     # incandescent lantern heart & marble gleam
        "a": P["glass"][4],     # beveled cyan lantern glass edge
        "A": P["glass"][5],     # bright sky-aether glass pane
        "C": P["glass"][6],     # pale ice-cyan glass highlight
        "m": P["coolwhite"][2], # shaded alabaster marble base
        "M": P["coolwhite"][4], # mid alabaster marble
        "L": P["white"][5],     # sunlit alabaster plinth top
        "p": P["stone"][1],     # dark base border
        "P": P["stone"][3],     # shaded marble drum
    }
    rows = [
        "................",
        ".......YA.......",
        ".......Bb.......",
        ".....bYGGYb.....",
        "....bYGGGGBb....",
        "...bYGGGGGGgb...",
        "...bgBBBBBBgb...",
        "....dCAWWGAd....",
        "....dAYWWYAd....",
        "....dCAWWGAd....",
        "....daAGGgad....",
        "....bYGGGGgb....",
        ".....bBBBBb.....",
        ".....bBdbBb.....",
        ".......Bb.......",
        "......bYBb......",
        "......WLm.......",
        "......WLMm......",
        "......WLMm......",
        ".......Mm.......",
        "......bYBb......",
        ".......Bb.......",
        ".......Bb.......",
        "......bGBb......",
        ".....bYBBgb.....",
        "....pWLLMMmp....",
        "...pWLLLMMMmp...",
        "...pYBMMMMBBp...",
        "...pMMPPPPppp...",
        "...sppppppppps..",
        "....ssssssssss..",
        "................",
    ]
    c.paint_map(rows, pal)
    return c


def main() -> None:
    P = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "si-flowers-a": make_flowers_a,
        "si-flowers-b": make_flowers_b,
        "si-globe": make_globe,
        "si-hammock": make_hammock,
        "si-haybale": make_haybale,
        "si-hearth": make_hearth,
        "si-helm": make_helm,
        "si-incense": make_incense,
        "si-ladder": make_ladder,
        "si-lamp": make_lamp,
    }
    for item_id, fn in builders.items():
        canvas = fn(P)
        canvas.save(OUT_DIR, item_id)
        print(f"Generated {item_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
