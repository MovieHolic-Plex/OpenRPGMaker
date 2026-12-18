"""Dual Contact-Sheet Visual QA Builder for building-gen (Parts Sheet + In-World Compounds Sheet)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .assemble import AssembledCompound
from .palette import TILE_SIZE

FONT_CANDIDATES = [
    "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for fp in FONT_CANDIDATES:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def render_qa_sheets(
    spec: dict[str, Any],
    part_images: dict[str, Image.Image],
    compounds: list[AssembledCompound],
    out_dir: str | Path,
    *,
    part_scale: int = 3,
    compound_scale: int = 2,
) -> tuple[Path, Path | None]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    f_title = _font(13)
    f_lbl = _font(10)

    # 1. Modular Parts Sheet
    parts_meta = spec.get("parts") or []
    cols = 5
    cell_w, cell_h = 240, 190
    rows_n = max(1, (len(parts_meta) + cols - 1) // cols)
    p_canvas = Image.new("RGBA", (cols * cell_w + 24, rows_n * cell_h + 46), (16, 20, 28, 255))
    p_dr = ImageDraw.Draw(p_canvas)
    kit_title = str(spec.get("title") or spec.get("kitId") or "building-gen kit")
    p_dr.text((14, 12), f"{kit_title} — Modular Parts ({len(parts_meta)} pcs, {part_scale}x)", font=f_title, fill=(232, 240, 252, 255))

    for idx, pdef in enumerate(parts_meta):
        pid = str(pdef["id"])
        role = str(pdef.get("role", ""))
        im = part_images.get(pid)
        if im is None:
            continue
        cx = 12 + (idx % cols) * cell_w
        cy = 40 + (idx // cols) * cell_h
        p_dr.rounded_rectangle([cx, cy, cx + cell_w - 8, cy + cell_h - 8], radius=6, fill=(24, 30, 42, 255), outline=(52, 66, 88, 255), width=1)
        scale = part_scale
        while (im.width * scale > cell_w - 24 or im.height * scale > cell_h - 54) and scale > 1:
            scale -= 1
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        ix = cx + (cell_w - 8 - up.width) // 2
        iy = cy + 8 + (cell_h - 56 - up.height) // 2
        p_canvas.alpha_composite(up, (ix, iy))
        p_dr.text((cx + 8, cy + cell_h - 38), pid[:28], font=f_lbl, fill=(224, 234, 248, 255))
        p_dr.text((cx + 8, cy + cell_h - 24), f"{role} ({im.width//16}x{im.height//16})", font=f_lbl, fill=(132, 178, 246, 255))

    parts_out = out / "parts-qa.png"
    p_canvas.save(parts_out, format="PNG", optimize=True)

    if not compounds:
        return parts_out, None

    # 2. Assembled Compounds In-World Ground QA Sheet
    pad = 16
    cards: list[Image.Image] = []
    for comp in compounds:
        gw, gh = comp.width * TILE_SIZE, comp.height * TILE_SIZE
        # Add 2 tiles margin around compound to show walkable courtyard & south door access clearly
        mw, mh = gw + TILE_SIZE * 4, gh + TILE_SIZE * 4
        scene = Image.new("RGBA", (mw, mh), (32, 42, 36, 255))
        sdr = ImageDraw.Draw(scene)
        for gy in range(0, mh, TILE_SIZE):
            for gx in range(0, mw, TILE_SIZE):
                col = (38, 48, 42, 255) if ((gx // TILE_SIZE) + (gy // TILE_SIZE)) % 2 == 0 else (33, 43, 37, 255)
                sdr.rectangle([gx, gy, gx + TILE_SIZE - 1, gy + TILE_SIZE - 1], fill=col)

        ox, oy = TILE_SIZE * 2, TILE_SIZE * 1
        scene.alpha_composite(comp.image, (ox, oy))

        # Reference 24x32 human scale marker right at access cell!
        acc0 = comp.access[0]
        hx = ox + acc0["dx"] * TILE_SIZE + (comp.door["w"] * TILE_SIZE - 24) // 2
        hy = oy + acc0["dy"] * TILE_SIZE - 10
        sdr.rounded_rectangle([hx + 4, hy + 26, hx + 20, hy + 31], radius=2, fill=(18, 22, 28, 255))
        sdr.rounded_rectangle([hx + 5, hy + 12, hx + 19, hy + 28], radius=3, fill=(76, 136, 226, 255), outline=(22, 30, 46, 255))
        sdr.ellipse([hx + 6, hy + 2, hx + 18, hy + 14], fill=(242, 206, 172, 255), outline=(44, 30, 28, 255))

        up_scene = scene.resize((mw * compound_scale, mh * compound_scale), Image.NEAREST)
        card = Image.new("RGBA", (up_scene.width + 20, up_scene.height + 54), (22, 28, 38, 255))
        cdr = ImageDraw.Draw(card)
        cdr.rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=8, outline=(62, 78, 102, 255), width=1)
        cdr.text((10, 8), f"{comp.name}  [{comp.topology}]", font=f_title, fill=(238, 244, 252, 255))
        cdr.text(
            (10, 27),
            f"{comp.id} · {comp.tier.upper()} {comp.width}x{comp.height} ({comp.width*comp.height} cells) · door=({comp.door['dx']},{comp.door['dy']},{comp.door['w']}w) · open={comp.open_cell_ratio*100:.0f}%",
            font=f_lbl,
            fill=(146, 196, 248, 255),
        )
        card.alpha_composite(up_scene, (10, 44))
        cards.append(card)

    tot_w = max(c.width for c in cards) + pad * 2
    tot_h = sum(c.height for c in cards) + pad * (len(cards) + 1)
    c_canvas = Image.new("RGBA", (tot_w, tot_h), (14, 18, 26, 255))
    cy = pad
    for c in cards:
        c_canvas.alpha_composite(c, ((tot_w - c.width) // 2, cy))
        cy += c.height + pad

    comp_out = out / "compounds-qa.png"
    c_canvas.save(comp_out, format="PNG", optimize=True)
    return parts_out, comp_out
