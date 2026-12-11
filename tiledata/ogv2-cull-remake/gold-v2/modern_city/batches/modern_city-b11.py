#!/usr/bin/env python3
"""Bespoke gold-standard pixel art generator for micro-batch modern_city-b11 (10 items).

Every sprite is individually hand-authored pixel-by-pixel with distinct non-boxy
silhouettes, clear 3/4 top-down orthographic depth, directional upper-left lighting,
material-colored contours, grounded contact shadows, and 100% locked colors from
harness/object-gen-v2/palettes/hunter-gate.json.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().parent / "modern_city-b11.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "modern_city-b11_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


def render_grid(
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    expected_w: int,
    expected_h: int,
    sprite_id: str,
) -> Image.Image:
    if len(rows) != expected_h:
        raise ValueError(f"{sprite_id}: expected {expected_h} rows, got {len(rows)}")
    img = Image.new("RGBA", (expected_w, expected_h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != expected_w:
            raise ValueError(
                f"{sprite_id} row {y}: expected width {expected_w}, got {len(row)} ({row!r})"
            )
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise KeyError(f"{sprite_id} row {y} col {x}: unknown symbol {ch!r}")
            px[x, y] = cmap[ch]
    return img


def make_laundry_basket(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """1. mc-in-r10-home-laundry-basket (16x16): Rattan basket with folded towels & striped shirt."""
    cmap = {
        # Rattan weave (cha ramp)
        "c": R["cha"][1],  # dark rattan outline
        "a": R["cha"][0],  # deepest shadow rattan contour
        "d": R["cha"][3],  # shaded weave
        "D": R["cha"][4],  # right-side mid-dark weave
        "M": R["cha"][5],  # warm mid rattan
        "L": R["cha"][6],  # sunlit rattan weave
        "R": R["cha"][7],  # bright upper-left braided rim highlight
        # Folded white towel & shirt stripes
        "w": R["white"][2],
        "s": R["white"][3],
        "W": R["white"][5],
        "H": R["white"][6],
        # Striped blue shirt
        "b": R["blue"][1],
        "B": R["blue"][3],
        "C": R["blue"][4],
        "E": R["blue"][5],
        # Folded coral-pink hand towel
        "q": R["pink"][2],
        "p": R["pink"][4],
        "P": R["pink"][5],
        # Grounded floor contact shadow
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "....wHHHwCCEb...",
        "...wHHHHsBBBBb..",
        "..wHHssHWWHHHWb.",
        ".cRWPPpHWCBBBCbc",
        "cR.LPPpqWWHHHW.D",
        "cR.qpppWWbBBBb.D",
        ".cRRRRLLLLDDDDaa",
        "..ccddMMMMdddda.",
        "..cRLRLMLDLDdaa.",
        "..cLRLRMDLDdDaa.",
        "..cRLRMMLDLDdaa.",
        "...cLRMMDLDdaa..",
        "...ccLMMMDDaaZ..",
        "....ccccccccZZZ.",
        ".....ZZZZZZZZZ..",
    ]
    return render_grid(rows, cmap, 16, 16, "mc-in-r10-home-laundry-basket")


def make_hat_stand(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """2. mc-in-r10-dept-hat-stand (16x32): Multi-tier stand with straw hat, crimson beret, and wide fedora."""
    cmap = {
        # Chrome/steel tree stand & disc pedestal
        "k": R["steel"][0],
        "s": R["steel"][2],
        "S": R["steel"][3],
        "m": R["steel"][4],
        "P": R["steel"][5],
        "H": R["steel"][6],
        # Top straw sun hat (cha + navy ribbon)
        "y": R["cha"][7],
        "Y": R["cha"][6],
        "C": R["cha"][5],
        "c": R["cha"][3],
        "a": R["cha"][1],
        "N": R["navy"][2],
        "n": R["navy"][1],
        # Middle-left crimson wool beret (red)
        "L": R["red"][5],
        "R": R["red"][4],
        "r": R["red"][3],
        "u": R["red"][1],
        "B": R["kuro"][2],
        # Lower-right classic brown fedora (soil + warm gold band)
        "F": R["soil"][5],
        "f": R["soil"][4],
        "e": R["soil"][3],
        "E": R["soil"][2],
        "o": R["soil"][0],
        "G": R["orange"][5],
        "g": R["orange"][3],
        # Contact shadow
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        ".....yyyyyy.....",
        "....yYYYYYYC....",
        "....yYCCCCcc....",
        "....cNNNNNnn....",
        "..yyYYYYYYYYCc..",
        "..yYYYCCCCCCca..",
        "...aaccccccaa...",
        ".......HS.......",
        "....u..HS.......",
        "..uLLRrHS.......",
        ".uLRRRRrS.......",
        ".urrrrruS.......",
        "..uBBBBuS.......",
        "...sPPPmS.......",
        ".......HS.fFeF..",
        ".......HS.fFFee.",
        ".......HS.fGGGg.",
        ".......HSffFFFee",
        ".......HPfEEEEeo",
        ".......HSsooooo.",
        ".......HSsmm....",
        ".......HS.......",
        ".......HS.......",
        ".......HS.......",
        ".....sPHSms.....",
        "...sHPPPPSSSs...",
        "..sHPPPsSSSSSs..",
        "..sPPSSSSSSsss..",
        "...kkkkkkkkkkZ..",
        "....ZZZZZZZZZZ..",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-hat-stand")


def make_mannequin_casual(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """3. mc-in-r10-dept-mannequin-casual (16x32): Breton-striped knit sweater & cuffed blue jeans."""
    cmap = {
        # Wood neck finial & oval ash-wood display base
        "t": R["cha"][6],
        "T": R["cha"][4],
        "u": R["cha"][2],
        "A": R["cedar"][6],
        "a": R["cedar"][5],
        "c": R["cedar"][3],
        "C": R["cedar"][1],
        # Breton knit sweater (cream-white & navy stripes)
        "H": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "q": R["white"][1],
        "N": R["navy"][3],
        "n": R["navy"][2],
        "k": R["navy"][0],
        # Tan leather belt + small hip crossbody bag
        "L": R["cha"][6],
        "l": R["cha"][5],
        "b": R["cha"][3],
        # Fitted blue denim jeans
        "E": R["blue"][5],
        "D": R["blue"][4],
        "d": R["blue"][3],
        "j": R["blue"][2],
        "i": R["blue"][1],
        "J": R["blue"][0],
        # Chrome stand pin & shadow
        "P": R["steel"][5],
        "S": R["steel"][3],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "......tttt......",
        "......tTTu......",
        ".....wHWWwq.....",
        "....WHwwwwWq....",
        "...WHHHHHHHWw...",
        "..kNNNNNNNNnnk..",
        "..WHlHHHHHHWWq..",
        "..kNNlNNNNnnnk..",
        "..WHHHlHHHHWWq..",
        "..kNNNNlNNnnnk..",
        "..qWHHHHlHHWwq..",
        "...kNNNNNlNnk...",
        "...qWHHHHWWLLb..",
        "....bllHHllLLb..",
        "....JDDDiiddLL..",
        "....JDEdiidjb...",
        "....JDEdiiddJ...",
        "....JDDdiiddJ...",
        "....JDDdJiddJ...",
        "....JDddJjjjJ...",
        "....JDdJ.JjjJ...",
        "....WHWJ.JWwJ...",
        "....JJJJ.JJJJ...",
        ".......PS.......",
        ".....aaPScc.....",
        "...aAAAAAcccc...",
        "..aAAAaccccccc..",
        "...aaacccccccZ..",
        "....CCCCCCCCZZ..",
        ".....ZZZZZZZZ...",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-mannequin-casual")


def make_mannequin_coat(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """4. mc-in-r10-dept-mannequin-coat (16x32): Camel trench coat with tied belt & draped crimson scarf."""
    cmap = {
        # Dark walnut finial
        "f": R["darkwood"][5],
        "F": R["darkwood"][3],
        "o": R["darkwood"][1],
        # Burgundy cashmere scarf + fringe
        "L": R["red"][5],
        "R": R["red"][4],
        "r": R["red"][3],
        "u": R["red"][1],
        # Camel trench coat (cha ramp + warm gold buckle)
        "H": R["cha"][7],
        "C": R["cha"][6],
        "c": R["cha"][5],
        "m": R["cha"][4],
        "d": R["cha"][3],
        "k": R["cha"][1],
        "G": R["orange"][5],
        # Brushed steel post & 3/4 oval steel pedestal
        "P": R["steel"][5],
        "S": R["steel"][3],
        "s": R["steel"][2],
        "K": R["steel"][0],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "......ffff......",
        "......fFFo......",
        ".....uLRRRu.....",
        "....uLRRRRru....",
        "..kHHuLRRruCmk..",
        "..kHHCuLRrCCmk..",
        "..kHCdCLRuCdmk..",
        "..kHCdCLRccdmk..",
        "..kHCdCurccdmk..",
        "..kHCdCCkcmdmk..",
        "..kHCdCCCCkdmk..",
        "..kHCkmmGGdkmk..",
        "..kddkCCcmdkdk..",
        "..kCCkCCcmdkck..",
        "..kkkHCCcmddkk..",
        "...kHCCcmdmdmk..",
        "..kHHCCcmddmmk..",
        "..kHCCccmdcddk..",
        "..kHCCcmddcddk..",
        "..kkCCcmddcdkk..",
        "...kkkkk.kkkk...",
        ".......PS.......",
        ".......PS.......",
        ".......PS.......",
        ".....sPPSss.....",
        "...sPPPPSSSSs...",
        "..sPPPsSSSSSSs..",
        "...ssSSSSSSssZ..",
        "....KKKKKKKKZZ..",
        ".....ZZZZZZZZ...",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-mannequin-coat")


def make_mannequin_dress(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """5. mc-in-r10-dept-mannequin-dress (16x32): Flared crimson evening gown on boutique bust form."""
    cmap = {
        # Brass/gold finial & pedestal trim
        "G": R["orange"][5],
        "g": R["orange"][3],
        # Porcelain ivory upper bust & pearl necklace
        "H": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "q": R["white"][1],
        # Satin crimson flare gown (pink highlight + red folds)
        "P": R["pink"][4],
        "L": R["red"][5],
        "R": R["red"][4],
        "r": R["red"][3],
        "d": R["red"][2],
        "u": R["red"][1],
        "k": R["red"][0],
        # Boutique pedestal & shadow
        "s": R["steel"][4],
        "S": R["steel"][2],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "......GGGG......",
        "......Gggq......",
        ".....wHWWwq.....",
        "...wHHWWWWwwq...",
        "...wLrHHHHrww...",
        "....uLRwwRdu....",
        "....uPLRRrdu....",
        ".....uLRRrdu....",
        ".....uLRrrdu....",
        ".....uPLLPdu....",
        "....uLRRRRdu....",
        "...uLPRRrRRdu...",
        "...uLRRdrRRddu..",
        "..uLPRRdrRdrdu..",
        "..uLRRddrRdrddu.",
        "..uLPRdrLRdrrdu.",
        ".uLPRRdrLRdrrdu.",
        ".uLRRddrRddrrddu",
        ".uLPRdrRRddrdrdu",
        ".ukRRdrLRddrduku",
        "..ukkurRRdrdukk.",
        ".....kukkkuk....",
        ".......sS.......",
        ".......sS.......",
        ".....wWsSww.....",
        "...wHHHHWWWWw...",
        "..wHHHwWWWWwwq..",
        "...ggGGGGGGggZ..",
        "....qqqqqqqqZZ..",
        ".....ZZZZZZZZ...",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-mannequin-dress")


def make_mannequin_kids(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """6. mc-in-r10-dept-mannequin-kids (16x32): Small child mannequin in yellow raincoat & red backpack."""
    cmap = {
        # Child wood finial
        "f": R["cha"][6],
        "F": R["cha"][4],
        "c": R["cha"][2],
        # Bright golden-yellow hooded raincoat (orange + cha highlight)
        "Y": R["orange"][5],
        "y": R["cha"][7],
        "O": R["orange"][4],
        "o": R["orange"][3],
        "a": R["orange"][2],
        "k": R["orange"][0],
        # Structured red school backpack (randoseru) + straps
        "L": R["red"][5],
        "R": R["red"][4],
        "r": R["red"][3],
        "u": R["red"][1],
        # Kids jeans/boots & cheerful white/sky-blue podium
        "B": R["blue"][4],
        "b": R["blue"][3],
        "n": R["blue"][1],
        "H": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "S": R["steel"][3],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....ffff.......",
        ".....fFFc.......",
        "....oYYYYo......",
        "...oyYooYyoLLu..",
        "..kYrYYYYrYRRRu.",
        "..kYrYHYYrYRHru.",
        "..kYoYOOYoYRRru.",
        "..kYoYHYooYkruu.",
        "..kYoYOOYook....",
        "..kkYYHYYYok....",
        "...kYYOOYYok....",
        "...kkYYYYkkk....",
        "....kkkkkkk.....",
        ".....nBBnbbn....",
        ".....nBBnbbn....",
        ".....nYYnoYn....",
        ".....nnnnnnn....",
        "......wSSw......",
        "....wHHHHWWw....",
        "...wHHHHHWWWw...",
        "...BBBBBBBBbb...",
        "...wWWWWWWWwwZ..",
        "....nnnnnnnnZZ..",
        ".....ZZZZZZZZ...",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-mannequin-kids")


def make_mannequin_suit(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """7. mc-in-r10-dept-mannequin-suit (16x32): Navy suit, crisp white shirt & red tie on round base."""
    cmap = {
        # Mahogany finial & round walnut base
        "f": R["darkwood"][5],
        "F": R["darkwood"][3],
        "o": R["darkwood"][1],
        "A": R["floorwood"][5],
        "a": R["floorwood"][4],
        "w": R["floorwood"][2],
        "W": R["floorwood"][0],
        # Crisp white dress shirt & pocket square
        "H": R["white"][6],
        "S": R["white"][5],
        "s": R["white"][3],
        # Red silk necktie
        "L": R["red"][5],
        "R": R["red"][4],
        "r": R["red"][2],
        # Tailored navy suit jacket & trousers
        "E": R["navy"][4],
        "N": R["navy"][3],
        "n": R["navy"][2],
        "d": R["navy"][1],
        "k": R["navy"][0],
        # Brass button / steel pin / shadow
        "G": R["cha"][6],
        "P": R["steel"][5],
        "m": R["steel"][3],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "......ffff......",
        "......fFFo......",
        ".....sHSSHs.....",
        "....nEHLLHEd....",
        "..kNNEHRRHENdk..",
        "..kNNnHRRHnndk..",
        "..kNNnSRRSnHdk..",
        "..kNNdnRRdnndk..",
        "..kNNdESRdnndk..",
        "..kNNdEnrdnndk..",
        "..kNNdnGddnndk..",
        "..kNndNNNNdddk..",
        "..kNndNGdddddk..",
        "..kHnkNNNddkHk..",
        "..kkkNNNNddkkk..",
        "....kNNNNddk....",
        "....kNNdkddk....",
        "....kENdkndk....",
        "....kNNdkndk....",
        "....kNNdkddk....",
        "....kNNdkddk....",
        "....kNNdkddk....",
        "....kkkk.kkk....",
        ".......Pm.......",
        ".....aaPmww.....",
        "...aAAAAAwwww...",
        "..aAAAawwwwwww..",
        "...aaawwwwwwwZ..",
        "....WWWWWWWWZZ..",
        ".....ZZZZZZZZ...",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-dept-mannequin-suit")


def make_appliance_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """8. mc-in-r10-home-appliance-rack (16x32): Two-tier open rack with 3/4 microwave & domed rice cooker."""
    cmap = {
        # Steel rack posts & hardware
        "k": R["steel"][0],
        "K": R["steel"][1],
        "s": R["steel"][3],
        "P": R["steel"][5],
        "H": R["steel"][6],
        # White & coolwhite appliance housings (clear 3/4 top vs bevel vs front separation)
        "T": R["coolwhite"][4],
        "t": R["coolwhite"][3],
        "v": R["coolwhite"][1],
        "L": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "q": R["white"][1],
        # Microwave glass door, glow & digital LEDs
        "g": R["glass"][1],
        "G": R["glass"][2],
        "c": R["glass"][5],
        "C": R["glass"][6],
        "b": R["kuro"][2],
        "E": R["foliage"][6],
        "O": R["orange"][4],
        "Y": R["orange"][5],
        # Warm oak shelves
        "A": R["cha"][6],
        "a": R["cha"][5],
        "m": R["cha"][3],
        "u": R["cha"][1],
        # Domed two-tone wine-red & white rice cooker
        "R": R["red"][4],
        "r": R["red"][3],
        "d": R["red"][1],
        # Ground shadow
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "..KKKKKKKKKKKK..",
        ".sKTTTTTTTTttKs.",
        ".sKTTvvTTvvttKs.",
        ".PKTTTTTTTTttKs.",
        ".PKLLLLLLLLLLKs.",
        ".PKwwwwwwwwwwKs.",
        ".PKWggggggHbbKs.",
        ".PKWgCGgggHEbKs.",
        ".PKWgcggggHssKs.",
        ".PKWggOYggHbOKs.",
        ".PKWWWWWWwwwwKs.",
        ".PKqKKKKKKKKqKs.",
        ".PAAAAAAAAAaamK.",
        ".PuuuuuuuuuuuuK.",
        ".P...dRRRRd...K.",
        ".P..dRRRRHRd..K.",
        ".P.dRRRRrrrRd.K.",
        ".P.sPPPPPHPPw.K.",
        ".P.qLLLLLLWWq.K.",
        ".P.qLLbbbbWWq.K.",
        ".P.qLLbYgbWWq.K.",
        ".P.qLLLWWWWWq.K.",
        ".P..qwwwwwwq..K.",
        ".PAAAAAAAAAaamK.",
        ".PammHHHHHHmmuk.",
        ".PKKKKKKKKKKKKK.",
        ".P.K........K.s.",
        ".P.Z........Z.s.",
        ".KZZZZZZZZZZZZK.",
        "..ZZZZZZZZZZZZZ.",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-home-appliance-rack")


def make_electric_fan(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """9. mc-in-r10-home-electric-fan (16x32): Standing fan with 3 crisp blue blades in round mesh cage."""
    cmap = {
        # White/coolwhite guard cage, motor & round base
        "L": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "q": R["white"][1],
        "c": R["coolwhite"][3],
        "C": R["coolwhite"][4],
        # Dark cage interior & chrome stand neck
        "k": R["steel"][0],
        "s": R["steel"][2],
        "S": R["steel"][3],
        "P": R["steel"][5],
        "H": R["steel"][6],
        # Sky-blue fan blades
        "E": R["glass"][6],
        "B": R["blue"][5],
        "b": R["blue"][4],
        "d": R["blue"][3],
        # Speed buttons on base & shadow
        "R": R["red"][4],
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "....qLLLLWWq....",
        "..qwLCcssccWwq..",
        "..qLcEBbssssCWq.",
        ".qWLcBBbsssBBcq.",
        ".qLsssbbsbBBdcq.",
        ".qLcsssLLBBddWq.",
        ".qLcsssLLsdddWq.",
        ".qWcssdbbssssWq.",
        ".qWcsdbbbssscwq.",
        "..qWcdbbdsscCwq.",
        "..qwccddssccww..",
        "...qwCCccccwwq..",
        "....qqWWWWwwq...",
        "......qWWwq.....",
        "......qLWwq.....",
        ".......HSk......",
        ".......HSk......",
        ".......HSk......",
        "......qLWwq.....",
        "......qLWwq.....",
        "......qLWwq.....",
        "......qLWwq.....",
        "......qLWwq.....",
        ".....wWLLWww....",
        "...wLLLLLWWWWw..",
        "..wLLLLwWWWWWWq.",
        "..wLLRbdWWWWwwq.",
        "...wwWWWWWWWWqZ.",
        "....qqqqqqqqqZZ.",
        ".....ZZZZZZZZZ..",
        "................",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-home-electric-fan")


def make_monstera(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """10. mc-in-r10-home-monstera (16x32): Lush split-leaf Monstera canopy in 3/4 white ceramic pot."""
    cmap = {
        # Rich multi-layered Monstera foliage & sunlit midribs
        "Y": R["green"][5],
        "G": R["green"][4],
        "g": R["green"][3],
        "F": R["foliage"][6],
        "L": R["foliage"][5],
        "M": R["foliage"][4],
        "m": R["foliage"][3],
        "d": R["foliage"][2],
        "D": R["foliage"][1],
        "k": R["foliage"][0],
        # Potting soil inside 3/4 rim
        "s": R["soil"][3],
        "S": R["soil"][1],
        "o": R["soil"][0],
        # Crisp white cylindrical ceramic pot
        "H": R["white"][6],
        "W": R["white"][5],
        "w": R["white"][3],
        "q": R["white"][2],
        "K": R["steel"][1],
        # Contact shadow
        "Z": R["kuro"][1],
    }
    rows = [
        "................",
        "...GFF...LLL....",
        "..GFYFd.LLMML...",
        ".dGFFYFdLMLMmd..",
        "..dFYMMdMM..md..",
        ".dGFMMmdMLFLmd..",
        "..dd.dGFFLmLFLm.",
        "....dGFYFMLmLL..",
        ".GFFdGFYFMLdmmd.",
        "GFYFMLdYFMmd....",
        "dGFMMd.FLFLmLLm.",
        ".d.dmdmMYMmdLFLm",
        "dGFMMmdmYMddm..d",
        "dGFMMdddkDdmLLmd",
        "..dmd.dDkD.mLFLm",
        ".dGMm.dDkD.dm..d",
        "..dd...dDk..dmmd",
        ".......dDk...dd.",
        "......dDkD......",
        ".....wWdDkw.....",
        "....wHSoSdWw....",
        "....wHSssSWw....",
        "....KHHHHWWK....",
        "....KHHWWwwK....",
        "....KHHWWwwK....",
        "....KHHWWwwK....",
        "....KHHWWwwK....",
        "....KHHWWwwK....",
        "....KwWWWWqK....",
        "....KqqqqqqKZ...",
        ".....KKKKKKZZZ..",
        "......ZZZZZZZZ..",
    ]
    return render_grid(rows, cmap, 16, 32, "mc-in-r10-home-monstera")


BUILDERS = {
    "mc-in-r10-home-laundry-basket": make_laundry_basket,
    "mc-in-r10-dept-hat-stand": make_hat_stand,
    "mc-in-r10-dept-mannequin-casual": make_mannequin_casual,
    "mc-in-r10-dept-mannequin-coat": make_mannequin_coat,
    "mc-in-r10-dept-mannequin-dress": make_mannequin_dress,
    "mc-in-r10-dept-mannequin-kids": make_mannequin_kids,
    "mc-in-r10-dept-mannequin-suit": make_mannequin_suit,
    "mc-in-r10-home-appliance-rack": make_appliance_rack,
    "mc-in-r10-home-electric-fan": make_electric_fan,
    "mc-in-r10-home-monstera": make_monstera,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()

    ramps = load_ramps()
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    for item in spec["items"]:
        item_id = item["id"]
        expected_w = int(item["w"]) * 16
        expected_h = int(item["h"]) * 16
        img = BUILDERS[item_id](ramps)
        if img.size != (expected_w, expected_h):
            raise RuntimeError(
                f"{item_id}: size mismatch {img.size} != {(expected_w, expected_h)}"
            )
        img.save(out_dir / f"{item_id}.png", format="PNG")
        print(f"wrote {item_id}.png ({expected_w}x{expected_h})")


if __name__ == "__main__":
    main()
