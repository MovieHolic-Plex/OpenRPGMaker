"""Global OPRN House Craft Sheet builder (v5 · IMG 2 of 3).

Generates `references/guides/house-craft-sheet.png` — the universal pixel-art
craft spine shared across ALL chipsets (non-building props only):
  1. Material-tinted 1px sel-out outlines (zero #000000 pure black).
  2. Top-left 45-deg key light + 1px front bevel highlight + 1px overhang lip.
  3. 2-4px pixel-cluster texture (no flat fillRect boxes).
  4. Uniform 2px opaque grounded contact shadow.
  5. 16px tile grid + 24x32 standing character scale anchor.
  6. Curated non-building OPRN gold anchors (furniture, counter, machine, vehicle, tree).
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from .primitives import PixelCanvas, make_ramp

FONT_BOLD_CANDIDATES = (
    "/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)
FONT_REG_CANDIDATES = (
    "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)


def load_font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    candidates = FONT_BOLD_CANDIDATES if bold else FONT_REG_CANDIDATES
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _make_rule1_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 1: Harsh #000000 outline (WRONG) vs material-tinted sel-out (RIGHT)."""
    ramp = make_ramp("#b8764a", steps=6)
    # RIGHT: sel-out wood crate
    good = PixelCanvas(16, 16)
    good.selout_box(1, 1, 14, 13, 5, ramp, seed=7)
    good.contact_shadow(2, 14, 12, 2)

    # WRONG: pure black border + muddy interior
    bad_img = good.to_image()
    px = bad_img.load()
    out_rgb = ramp[0]
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a == 255 and (r, g, b) == out_rgb:
                px[x, y] = (0, 0, 0, 255)
    return bad_img, good.to_image()


def _make_rule2_sample() -> Image.Image:
    """Rule 2: 45-deg top-left key light + 1px front bevel + 1px overhang lip."""
    ramp = make_ramp("#6b8aa6", steps=6)
    c = PixelCanvas(20, 20)
    c.selout_box(2, 1, 16, 17, 6, ramp, rim_hi=True, lip_shadow=True, grain=True, seed=19)
    c.contact_shadow(3, 18, 14, 2)
    return c.to_image()


def _make_rule3_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 3: Flat fillRect (WRONG) vs 2-4px pixel-cluster texture (RIGHT)."""
    ramp = make_ramp("#8c6244", steps=6)
    bad = PixelCanvas(16, 16)
    bad.selout_box(1, 1, 14, 13, 5, ramp, rim_hi=False, lip_shadow=False, grain=False)
    bad.rect(2, 2, 12, 4, ramp[4])
    bad.rect(2, 6, 12, 7, ramp[2])

    good = PixelCanvas(16, 16)
    good.selout_box(1, 1, 14, 13, 5, ramp, rim_hi=True, lip_shadow=True, grain=True, seed=42)
    # Add subtle plank seams & brass corner rivets
    good.hline(2, 9, 12, ramp[1])
    good.px(3, 7, "#e2c278")
    good.px(12, 7, "#e2c278")
    good.contact_shadow(2, 14, 12, 2)
    return bad.to_image(), good.to_image()


def _make_rule4_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 4: Floating sprite (WRONG) vs 2px opaque grounded contact shadow (RIGHT)."""
    ramp = make_ramp("#5c9872", steps=6)
    bad = PixelCanvas(16, 16)
    bad.cyl_cap(8, 4, 5, 2, 7, ramp, seed=3)

    good = PixelCanvas(16, 16)
    good.cyl_cap(8, 4, 5, 2, 7, ramp, seed=3)
    good.contact_shadow(3, 13, 10, 2)
    return bad.to_image(), good.to_image()


def _checker_bg(w: int, h: int, cell: int = 8) -> Image.Image:
    bg = Image.new("RGBA", (w, h), (38, 43, 56, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, min(w - 1, x + cell - 1), min(h - 1, y + cell - 1)], fill=(46, 52, 66, 255))
    return bg


def build_house_craft_sheet(
    refs_dir: str | Path,
    out_path: str | Path,
    *,
    hero_sprite: str | Path | None = None,
    anchor_ids: Sequence[str] | None = None,
) -> Path:
    """Render the global OPRN v5 House Craft Sheet PNG (IMG 2/3)."""
    rdir = Path(refs_dir)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    f_title = load_font(15, bold=True)
    f_sub = load_font(11, bold=False)
    f_card = load_font(11, bold=True)
    f_tiny = load_font(10, bold=False)

    W, H = 1040, 700
    canvas = Image.new("RGBA", (W, H), (22, 26, 35, 255))
    draw = ImageDraw.Draw(canvas)

    # Header bar
    draw.rectangle([0, 0, W, 52], fill=(30, 36, 49, 255))
    draw.line([(0, 52), (W, 52)], fill=(66, 78, 104, 255), width=2)
    draw.text((18, 9), "OPRN HOUSE CRAFT SPINE (v5 · IMG 2/3) — GLOBAL PIXEL-ART GRAMMAR", fill=(238, 243, 252, 255), font=f_title)
    draw.text(
        (18, 30),
        "Craft is FIXED across all chipsets · Color palette & mood come from IMG 3 (chipset style-sheet) · Non-building props ONLY (buildings -> building-gen)",
        fill=(152, 168, 196, 255),
        font=f_sub,
    )

    # Row 1: 4 Craft Grammar Cards (y = 66 .. 252)
    card_y = 66
    card_h = 186
    card_w = 242
    gap = 12
    x_start = 18

    rule_specs = [
        ("1. MATERIAL SEL-OUT (NO #000000)", "Tinted dark contour, zero #000", _make_rule1_samples()),
        ("2. 45° TOP-LEFT + BEVEL + LIP", "Top lit > 1px bevel > 1px lip", None),
        ("3. 2-4px CLUSTER TEXTURE", "Break flat fills w/ grain/rivets", _make_rule3_samples()),
        ("4. 2px GROUNDED SHADOW", "Opaque 2px base contact shadow", _make_rule4_samples()),
    ]

    for idx, (title, subtitle, pair) in enumerate(rule_specs):
        cx = x_start + idx * (card_w + gap)
        draw.rounded_rectangle([cx, card_y, cx + card_w, card_y + card_h], radius=8, fill=(31, 36, 48, 255), outline=(62, 72, 94, 255))
        draw.text((cx + 10, card_y + 8), title, fill=(138, 198, 255, 255), font=f_card)
        draw.text((cx + 10, card_y + 25), subtitle, fill=(168, 180, 202, 255), font=f_tiny)

        stage_y = card_y + 46
        stage_h = 128
        if pair is not None:
            bad_im, good_im = pair
            half_w = (card_w - 28) // 2
            for side, (im, tag, border_col, tag_col) in enumerate((
                (bad_im, "WRONG", (220, 82, 82, 255), (255, 130, 130, 255)),
                (good_im, "RIGHT", (72, 202, 132, 255), (124, 236, 172, 255)),
            )):
                bx = cx + 10 + side * (half_w + 8)
                bg = _checker_bg(half_w, stage_h)
                canvas.alpha_composite(bg, (bx, stage_y))
                draw.rectangle([bx, stage_y, bx + half_w - 1, stage_y + stage_h - 1], outline=border_col, width=2)
                scaled = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
                px = bx + (half_w - scaled.width) // 2
                py = stage_y + 22 + (stage_h - 26 - scaled.height) // 2
                canvas.alpha_composite(scaled, (px, py))
                draw.text((bx + 6, stage_y + 4), tag, fill=tag_col, font=f_card)
        else:
            # Rule 2 single zoomed lighting diagram with explicit callouts
            bx = cx + 10
            bw = card_w - 20
            bg = _checker_bg(bw, stage_h)
            canvas.alpha_composite(bg, (bx, stage_y))
            draw.rectangle([bx, stage_y, bx + bw - 1, stage_y + stage_h - 1], outline=(72, 202, 132, 255), width=2)
            im = _make_rule2_sample()
            scaled = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
            px = bx + 12
            py = stage_y + (stage_h - scaled.height) // 2
            canvas.alpha_composite(scaled, (px, py))
            # Crisp callout labels on right side pointing to exact sprite rows (5x scale)
            lx = px + scaled.width + 8
            callouts = [
                (py + 18, py + 12, "TOP LIT", (255, 234, 158, 255)),
                (py + 37, py + 30, "1px BEVEL", (142, 224, 255, 255)),
                (py + 42, py + 48, "1px LIP", (255, 162, 128, 255)),
                (py + 68, py + 68, "FRONT", (196, 206, 224, 255)),
                (py + 94, py + 89, "2px SHDW", (166, 152, 212, 255)),
            ]
            for target_y, label_y, text_l, col_l in callouts:
                draw.line([(px + scaled.width - 10, target_y), (lx - 3, label_y + 5)], fill=col_l, width=1)
                draw.text((lx, label_y), text_l, fill=col_l, font=f_tiny)

    # Row 2: Scale Bar (Left) + Non-Building Gold OPRN Anchors (Right) (y = 266 .. 660)
    row2_y = 266
    row2_h = 394

    # Left panel: Rule 5 — 24x32 Character Scale Lineup on 16px Tile Grid
    scale_w = 340
    draw.rounded_rectangle([x_start, row2_y, x_start + scale_w, row2_y + row2_h], radius=8, fill=(31, 36, 48, 255), outline=(62, 72, 94, 255))
    draw.text((x_start + 10, row2_y + 8), "5. 16px GRID & 24×32 HERO SCALE", fill=(138, 198, 255, 255), font=f_card)
    draw.text((x_start + 10, row2_y + 25), "Bench=2×1 · Desk=2×2 · Truck=5×2 · Tree=3×4", fill=(168, 180, 202, 255), font=f_tiny)

    gx, gy, gw, gh = x_start + 12, row2_y + 46, scale_w - 24, row2_h - 60
    # Draw 16px-scaled (3x -> 48px) grid stage
    stage = Image.new("RGBA", (gw, gh), (40, 46, 58, 255))
    sd = ImageDraw.Draw(stage)
    tile3 = 48
    for x in range(0, gw, tile3):
        sd.line([(x, 0), (x, gh)], fill=(58, 66, 84, 255))
    for y in range(0, gh, tile3):
        sd.line([(0, y), (gw, y)], fill=(58, 66, 84, 255))
    baseline_y = gh - 26
    sd.line([(0, baseline_y), (gw, baseline_y)], fill=(104, 180, 255, 255), width=2)

    hero_p = Path(hero_sprite) if hero_sprite else (rdir / "guides" / "hero-scale-24x32.png")
    lineup_items: list[tuple[str, Path]] = []
    if hero_p.is_file():
        with Image.open(hero_p) as him:
            if him.size != (24, 32):
                raise ValueError(f"hero_sprite must be 24x32 px, got {him.size[0]}x{him.size[1]} ({hero_p})")
        lineup_items.append(("Hero\n24×32", hero_p))
    for cand_label, fname in (
        ("Bench\n32×16", "mc-c-campus-bench.png"),
        ("Desk\n32×32", "mc-c-campus-carrel.png"),
    ):
        cp = rdir / fname
        if cp.is_file():
            lineup_items.append((cand_label, cp))

    cursor_x = 14
    for lbl, sp in lineup_items:
        im = Image.open(sp).convert("RGBA")
        sc = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        stage.alpha_composite(sc, (cursor_x, baseline_y - sc.height))
        sd.text((cursor_x + 2, baseline_y + 4), lbl.replace("\n", " "), fill=(216, 224, 238, 255), font=f_tiny)
        cursor_x += sc.width + 14

    # Upper row of scale box: Truck 5x2 at 2x scale
    truck_p = rdir / "mc-prop-kr-porter-blue-r.png"
    if truck_p.is_file():
        tim = Image.open(truck_p).convert("RGBA")
        tsc = tim.resize((tim.width * 2, tim.height * 2), Image.NEAREST)
        stage.alpha_composite(tsc, (16, 18))
        sd.text((16 + tsc.width + 10, 26), "Truck 5×2\n(80×32)\n2× preview", fill=(198, 210, 228, 255), font=f_tiny)

    canvas.alpha_composite(stage, (gx, gy))
    draw.rectangle([gx, gy, gx + gw - 1, gy + gh - 1], outline=(76, 88, 114, 255))

    # Right panel: 6 Non-Building OPRN Gold Reference Anchors (3x + 1x inset)
    ax = x_start + scale_w + gap
    aw = W - ax - 18
    draw.rounded_rectangle([ax, row2_y, ax + aw, row2_y + row2_h], radius=8, fill=(31, 36, 48, 255), outline=(62, 72, 94, 255))
    draw.text((ax + 10, row2_y + 8), "6. OPRN NON-BUILDING CRAFT ANCHORS (3× + 1× INSET)", fill=(138, 198, 255, 255), font=f_card)
    draw.text((ax + 10, row2_y + 25), "Match this pixel crispness, bevel clarity, cluster density & grounded shadow — NOT these colors", fill=(168, 180, 202, 255), font=f_tiny)

    default_ids = (
        "mc-c-campus-bench",
        "mc-c-campus-aid-counter",
        "mc-c-campus-carrel",
        "mc-c-campus-scoreboard",
        "mc-prop-kr-porter-blue-r",
        "mc-c-city-tree-keyaki",
    )
    chosen_ids = list(anchor_ids) if anchor_ids else list(default_ids)
    anchor_paths = [rdir / f"{aid}.png" for aid in chosen_ids if (rdir / f"{aid}.png").is_file()]

    cols = 3
    rows = 2
    pad = 10
    cell_w = (aw - pad * (cols + 1)) // cols
    cell_h = (row2_h - 46 - pad * (rows + 1)) // rows

    for i, sp in enumerate(anchor_paths[:6]):
        c, r = i % cols, i // cols
        cx = ax + pad + c * (cell_w + pad)
        cy = row2_y + 44 + pad + r * (cell_h + pad)
        bg = _checker_bg(cell_w, cell_h)
        canvas.alpha_composite(bg, (cx, cy))
        draw.rectangle([cx, cy, cx + cell_w - 1, cy + cell_h - 1], outline=(76, 88, 114, 255))
        im = Image.open(sp).convert("RGBA")
        # Fit at largest integer scale <= 3
        max_w, max_h = cell_w - 20, cell_h - 28
        scale = 3
        while scale > 1 and (im.width * scale > max_w or im.height * scale > max_h):
            scale -= 1
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        # Position zoomed sprite slightly left/top when a 1x inset fits without overlap
        can_inset = scale >= 2 and (im.width <= cell_w - 16) and (im.height <= cell_h - 32)
        sc_x = cx + (10 if can_inset and sc.width + im.width + 20 <= cell_w else (cell_w - sc.width) // 2)
        sc_y = cy + 20 + (cell_h - 24 - sc.height) // 2
        if can_inset and (sc_x + sc.width > cx + cell_w - im.width - 10) and (sc_y + sc.height > cy + cell_h - im.height - 10):
            # Shift scaled sprite up slightly if there is vertical room (e.g. wide vehicle 80x32)
            if cy + 20 + sc.height + im.height + 10 <= cy + cell_h:
                sc_y = cy + 22
            else:
                can_inset = False
        canvas.alpha_composite(sc, (sc_x, sc_y))
        if can_inset:
            ix = cx + cell_w - im.width - 6
            iy = cy + cell_h - im.height - 6
            draw.rectangle([ix - 2, iy - 2, ix + im.width + 1, iy + im.height + 1], fill=(28, 32, 42, 255), outline=(104, 120, 152, 255))
            canvas.alpha_composite(im, (ix, iy))
        short_name = sp.stem.replace("mc-c-campus-", "").replace("mc-c-city-", "").replace("mc-prop-kr-", "")
        draw.text((cx + 6, cy + 4), f"{short_name} ({im.width}×{im.height} · {scale}×)", fill=(228, 234, 246, 255), font=f_tiny)

    # Footer bar
    draw.rectangle([0, H - 28, W, H], fill=(28, 33, 45, 255))
    draw.line([(0, H - 28), (W, H - 28)], fill=(54, 64, 86, 255))
    draw.text(
        (18, H - 21),
        "v5 Reference Pack: [IMG 1] view34-pairs.png (Geometry) + [IMG 2] house-craft-sheet.png (Craft) + [IMG 3] chipsets/<id>/style-sheet.png (World Palette & Anchors)",
        fill=(146, 162, 192, 255),
        font=f_tiny,
    )

    canvas.save(out)
    return out


def _make_pkmn_rule1_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 1: Gritty dark medieval grout (WRONG) vs clean high-key 3-tone GBA cel shading (RIGHT)."""
    # WRONG: muddy dark medieval roof with heavy dark grid crevices
    bad = PixelCanvas(16, 16)
    bad.rect(1, 1, 14, 14, "#24342c")
    bad.rect(2, 2, 12, 12, "#2f5444")
    for y in (5, 9, 13):
        bad.hline(2, y, 12, "#182820")
    for y in range(2, 14, 4):
        for x in range(4, 14, 4):
            bad.px(x + (2 if (y // 4) % 2 else 0), y + 1, "#182820")
            bad.px(x + (2 if (y // 4) % 2 else 0), y + 2, "#182820")

    # RIGHT: bright sunny GBA Pokémon roof — 3 crisp cel tones, zero dark crevice noise
    good = PixelCanvas(16, 16)
    good.rect(1, 1, 14, 14, "#266e5c")
    good.rect(2, 2, 12, 12, "#4ec498")
    good.rect(2, 2, 12, 3, "#86e8bc")
    good.hline(2, 2, 12, "#bdf8d8")
    good.hline(2, 6, 12, "#3aa680")
    good.hline(2, 10, 12, "#3aa680")
    good.rect(2, 12, 12, 2, "#2f8c6c")
    return bad.to_image(), good.to_image()


def _make_pkmn_rule2_sample() -> Image.Image:
    """Rule 2: Sunny 45° GBA lighting — bright cel roof/top, crisp 1px rim, clean pastel wall."""
    c = PixelCanvas(20, 20)
    # Clean tinted outline
    c.rect(2, 1, 16, 17, "#4c5c78")
    # Bright teal cel top (6px deep)
    c.rect(3, 2, 14, 6, "#58c4e8")
    c.rect(3, 2, 14, 2, "#9ae4ff")
    c.hline(3, 7, 14, "#dcf8ff")  # crisp 1px front bevel
    # Clean 1px cool-tinted eave shadow + smooth pastel cream front wall
    c.hline(3, 8, 14, "#b8c6dc")
    c.rect(3, 9, 14, 8, "#fcf6e8")
    c.rect(14, 9, 3, 8, "#e2e6f2")  # subtle right cool shade
    c.rect(4, 18, 12, 2, "#6c8498")  # clean tinted ground shadow
    return c.to_image()


def _make_pkmn_rule3_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 3: Dark spiky spruce noise (WRONG) vs plump bouncy GBA Pokémon foliage puffs (RIGHT)."""
    bad = PixelCanvas(16, 16)
    for y in range(2, 13):
        hw = max(1, (y - 1) // 2)
        for x in range(8 - hw, 8 + hw):
            bad.px(x, y, "#1b3a24" if (x + y) % 2 == 0 else "#2a5832")
    bad.rect(7, 13, 2, 2, "#3c2018")

    good = PixelCanvas(16, 16)
    # Plump 3-tier rounded GBA Pokémon leaf cloud (high-key lime -> vivid emerald -> cool teal shadow)
    for cy, rx, ry in ((5, 4, 3), (8, 6, 4), (10, 5, 3)):
        for y in range(16):
            for x in range(16):
                if ((x - 7.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    good.px(x, y, "#44b448")
    # Sunlit top-left puff highlights
    for cy, rx, ry in ((4, 3, 2), (7, 4, 2)):
        for y in range(16):
            for x in range(16):
                if ((x - 6.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    good.px(x, y, "#88e058")
    good.px(6, 3, "#c4f482")
    good.px(7, 3, "#c4f482")
    # Clean bottom cool-green shade + trunk
    for x in range(4, 12):
        good.px(x, 12, "#2a8446")
    good.rect(6, 13, 4, 2, "#b87846")
    good.px(6, 13, "#de9e64")
    return bad.to_image(), good.to_image()


def _make_pkmn_rule4_samples() -> tuple[Image.Image, Image.Image]:
    """Rule 4: Dark rustic tavern chest (WRONG) vs sleek pastel modern Pokémon indoor counter (RIGHT)."""
    bad = PixelCanvas(16, 16)
    bad.selout_box(1, 2, 14, 12, 4, make_ramp("#7a4626", steps=6), seed=11)
    bad.hline(2, 9, 12, "#2c160c")

    good = PixelCanvas(16, 16)
    good.rect(1, 2, 14, 12, "#547c88")
    good.rect(2, 3, 12, 4, "#c8f2ea")
    good.hline(2, 3, 12, "#ecfcf8")
    good.hline(2, 6, 12, "#ffffff")  # crisp clean bevel
    good.hline(2, 7, 12, "#88bfb8")  # clean 1px under-lip
    good.rect(2, 8, 12, 5, "#f4f8fc")
    good.rect(3, 9, 4, 3, "#9ae0d4")
    good.rect(9, 9, 4, 3, "#9ae0d4")
    good.rect(2, 14, 12, 2, "#8ca4b8")
    return bad.to_image(), good.to_image()


def build_pokemon_craft_sheet(
    refs_dir: str | Path,
    out_path: str | Path,
    *,
    hero_sprite: str | Path | None = None,
    scarloxy_dir: str | Path | None = None,
) -> Path:
    """Render the GBA/DS Pokémon-Like Craft Spine Sheet PNG (v5 · IMG 2/3 for --craft-spine gba-pokemon)."""
    import json as _json

    rdir = Path(refs_dir)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    repo_root = rdir.parent.parent.parent  # harness/object-gen-v2/references -> repo root

    f_title = load_font(15, bold=True)
    f_sub = load_font(11, bold=False)
    f_card = load_font(11, bold=True)
    f_tiny = load_font(10, bold=False)

    W, H = 1040, 700
    canvas = Image.new("RGBA", (W, H), (28, 36, 48, 255))
    draw = ImageDraw.Draw(canvas)

    # Header bar (sunny teal/emerald accent)
    draw.rectangle([0, 0, W, 52], fill=(24, 56, 68, 255))
    draw.line([(0, 52), (W, 52)], fill=(84, 198, 168, 255), width=2)
    draw.text((18, 9), "GBA / DS POKEMON-LIKE CRAFT SPINE (v5 · IMG 2/3) — HIGH-KEY CEL PIXEL GRAMMAR", fill=(242, 252, 248, 255), font=f_title)
    draw.text(
        (18, 30),
        "Sunny high-key palette (L>=54 >=58%) · Clean 3-tone cel clusters (crevices <=10%) · NO medieval wood grime/grout · Buildings & props unified",
        fill=(176, 228, 214, 255),
        font=f_sub,
    )

    card_y, card_h, card_w, gap, x_start = 66, 186, 242, 12, 18
    rule_specs = [
        ("1. HIGH-KEY 3-TONE CEL", "Clean bright roof, NO dark grout", _make_pkmn_rule1_samples()),
        ("2. SUNNY BEVEL + SMOOTH WALL", "Crisp 1px rim + pastel stucco", None),
        ("3. BOUNCY FOLIAGE PUFFS", "Plump 3-tier clouds, NO dark pine", _make_pkmn_rule3_samples()),
        ("4. MODERN PASTEL INDOOR", "Bright Poké-style, NO tavern wood", _make_pkmn_rule4_samples()),
    ]
    for idx, (title, subtitle, pair) in enumerate(rule_specs):
        cx = x_start + idx * (card_w + gap)
        draw.rounded_rectangle([cx, card_y, cx + card_w, card_y + card_h], radius=8, fill=(36, 46, 60, 255), outline=(74, 108, 122, 255))
        draw.text((cx + 10, card_y + 8), title, fill=(134, 236, 202, 255), font=f_card)
        draw.text((cx + 10, card_y + 25), subtitle, fill=(184, 206, 218, 255), font=f_tiny)

        stage_y, stage_h = card_y + 46, 128
        if pair is not None:
            bad_im, good_im = pair
            half_w = (card_w - 28) // 2
            for side, (im, tag, border_col, tag_col) in enumerate((
                (bad_im, "WRONG", (224, 92, 92, 255), (255, 146, 146, 255)),
                (good_im, "RIGHT", (72, 212, 146, 255), (138, 246, 192, 255)),
            )):
                bx = cx + 10 + side * (half_w + 8)
                bg = _checker_bg(half_w, stage_h)
                canvas.alpha_composite(bg, (bx, stage_y))
                draw.rectangle([bx, stage_y, bx + half_w - 1, stage_y + stage_h - 1], outline=border_col, width=2)
                scaled = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
                px = bx + (half_w - scaled.width) // 2
                py = stage_y + 22 + (stage_h - 26 - scaled.height) // 2
                canvas.alpha_composite(scaled, (px, py))
                draw.text((bx + 6, stage_y + 4), tag, fill=tag_col, font=f_card)
        else:
            bx, bw = cx + 10, card_w - 20
            bg = _checker_bg(bw, stage_h)
            canvas.alpha_composite(bg, (bx, stage_y))
            draw.rectangle([bx, stage_y, bx + bw - 1, stage_y + stage_h - 1], outline=(72, 212, 146, 255), width=2)
            im = _make_pkmn_rule2_sample()
            scaled = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
            px = bx + 12
            py = stage_y + (stage_h - scaled.height) // 2
            canvas.alpha_composite(scaled, (px, py))
            lx = px + scaled.width + 8
            for target_y, label_y, text_l, col_l in (
                (py + 16, py + 10, "BRIGHT TOP", (166, 236, 255, 255)),
                (py + 36, py + 28, "1px GLINT", (255, 255, 255, 255)),
                (py + 42, py + 46, "COOL EAVE", (188, 206, 236, 255)),
                (py + 68, py + 66, "SMOOTH WALL", (252, 246, 232, 255)),
                (py + 92, py + 88, "TINT SHDW", (152, 208, 198, 255)),
            ):
                draw.line([(px + scaled.width - 10, target_y), (lx - 3, label_y + 5)], fill=col_l, width=1)
                draw.text((lx, label_y), text_l, fill=col_l, font=f_tiny)

    row2_y, row2_h, scale_w = 266, 394, 340
    draw.rounded_rectangle([x_start, row2_y, x_start + scale_w, row2_y + row2_h], radius=8, fill=(36, 46, 60, 255), outline=(74, 108, 122, 255))
    draw.text((x_start + 10, row2_y + 8), "5. GBA POKEMON SCALE & GATE TARGETS", fill=(134, 236, 202, 255), font=f_card)
    draw.text((x_start + 10, row2_y + 25), "Hero 24×32 · Tree 2×3 · House 5×5 · Gym 7×7", fill=(184, 206, 218, 255), font=f_tiny)

    gx, gy, gw, gh = x_start + 12, row2_y + 46, scale_w - 24, row2_h - 60
    stage = Image.new("RGBA", (gw, gh), (46, 58, 72, 255))
    sd = ImageDraw.Draw(stage)
    for x in range(0, gw, 48):
        sd.line([(x, 0), (x, gh)], fill=(64, 78, 96, 255))
    for y in range(0, gh, 48):
        sd.line([(0, y), (gw, y)], fill=(64, 78, 96, 255))
    baseline_y = gh - 26
    sd.line([(0, baseline_y), (gw, baseline_y)], fill=(94, 218, 174, 255), width=2)

    hero_p = Path(hero_sprite) if hero_sprite else (rdir / "guides" / "hero-scale-24x32.png")
    if hero_p.is_file():
        him = Image.open(hero_p).convert("RGBA")
        sc = him.resize((him.width * 3, him.height * 3), Image.NEAREST)
        stage.alpha_composite(sc, (18, baseline_y - sc.height))
        sd.text((18, baseline_y + 4), "Hero 24×32 (3×)", fill=(224, 238, 246, 255), font=f_tiny)

    rules_txt = (
        "gba-pokemon Gate:\n"
        "• high_key (L>=54) >= 58%\n"
        "• dark_crevice (L<38) <= 10%\n"
        "• sel-out (dk <= 0.85, #000=0)\n"
        "• crisp cel clusters (fl <= 0.55)\n"
        "• cool-tinted shadows, NO grime\n"
        "• model: gpt-6.3-astra (medium)"
    )
    sd.multiline_text((16, 16), rules_txt, fill=(214, 242, 232, 255), font=f_tiny, spacing=5)
    canvas.alpha_composite(stage, (gx, gy))
    draw.rectangle([gx, gy, gx + gw - 1, gy + gh - 1], outline=(82, 118, 132, 255))

    # Row 2 Right: 6 Real GBA Pokémon-Like Reference Crops from Scarloxy pack
    ax = x_start + scale_w + gap
    aw = W - ax - 18
    draw.rounded_rectangle([ax, row2_y, ax + aw, row2_y + row2_h], radius=8, fill=(36, 46, 60, 255), outline=(74, 108, 122, 255))
    draw.text((ax + 10, row2_y + 8), "6. POKEMON-LIKE VIBE ANCHORS (BRIGHT CEL ENERGY · REDRAW IN v5 QUALITY)", fill=(134, 236, 202, 255), font=f_card)
    draw.text((ax + 10, row2_y + 25), "Keep this sunny readability, clean walls & rounded silhouettes — upgrade pixel precision w/ Derek Yu laws", fill=(184, 206, 218, 255), font=f_tiny)

    sc_root = Path(scarloxy_dir) if scarloxy_dir else (repo_root / "public" / "assets" / "scarloxy")
    manifest_p = repo_root / "src" / "assets" / "scarloxyPackManifest.json"
    crops: list[tuple[str, Image.Image]] = []
    if manifest_p.is_file() and sc_root.is_dir():
        mdata = _json.loads(manifest_p.read_text("utf-8"))
        want = [
            ("grassland", "house-small"),
            ("grassland", "hospital"),
            ("grassland", "green-tree-bushy"),
            ("wilds", "palm"),
            ("wilds", "arena-plant"),
            ("wilds", "ruin-gate"),
        ]
        sheet_imgs: dict[str, Image.Image] = {}
        block_map: dict[tuple[str, str], dict] = {}
        for sh in mdata.get("chipsets", []):
            k = sh["file"].replace("scarloxy-chipset-", "").replace(".png", "")
            sp = sc_root / sh["file"]
            if sp.is_file():
                sheet_imgs[k] = Image.open(sp).convert("RGBA")
                for b in sh["blocks"]:
                    block_map[(k, b["name"])] = b
        for k, bname in want:
            b = block_map.get((k, bname))
            im = sheet_imgs.get(k)
            if b and im:
                x0, y0 = b["col"] * 16, b["row"] * 16
                crops.append((bname, im.crop((x0, y0, x0 + b["w"] * 16, y0 + b["h"] * 16))))

    cols, rows, pad = 3, 2, 10
    cell_w = (aw - pad * (cols + 1)) // cols
    cell_h = (row2_h - 46 - pad * (rows + 1)) // rows
    for i, (lbl, im) in enumerate(crops[:6]):
        c, r = i % cols, i // cols
        cx = ax + pad + c * (cell_w + pad)
        cy = row2_y + 44 + pad + r * (cell_h + pad)
        bg = _checker_bg(cell_w, cell_h)
        canvas.alpha_composite(bg, (cx, cy))
        draw.rectangle([cx, cy, cx + cell_w - 1, cy + cell_h - 1], outline=(82, 118, 132, 255))
        max_w, max_h = cell_w - 16, cell_h - 26
        scale = 3
        while scale > 1 and (im.width * scale > max_w or im.height * scale > max_h):
            scale -= 1
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        canvas.alpha_composite(sc, (cx + (cell_w - sc.width) // 2, cy + 20 + (cell_h - 24 - sc.height) // 2))
        draw.text((cx + 6, cy + 4), f"{lbl} ({im.width}×{im.height} · {scale}×)", fill=(228, 242, 248, 255), font=f_tiny)

    draw.rectangle([0, H - 28, W, H], fill=(22, 46, 56, 255))
    draw.line([(0, H - 28), (W, H - 28)], fill=(64, 152, 132, 255))
    draw.text(
        (18, H - 21),
        "gba-pokemon Reference Pack: [IMG 1] view34-pairs.png (3/4 Geometry) + [IMG 2] pokemon-craft-sheet.png (High-Key GBA Cel Craft) + [IMG 3] chipset style-sheet",
        fill=(172, 224, 210, 255),
        font=f_tiny,
    )
    canvas.save(out)
    return out
