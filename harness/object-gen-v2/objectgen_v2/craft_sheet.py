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
