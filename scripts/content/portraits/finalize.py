"""out3 의 전신·흉상 → 저장소용: 분홍 테두리 제거, 여백 잘라내기, 144px 고밀도 도트(기본) 또는 256px Smooth PNG.

2026-12-01 개편:
- 기본(--style pixel-hd): 흉상 높이 144px / 전신 세로형 288px · 가로·동물형 144px(최대 폭 192px),
  이진 알파 + FASTOCTREE 128색(눈·장식 원색 보존) 고밀도 도트 규격.
- 선택(--style smooth): 흉상 높이 256px / 전신 세로형 512px · 가로·동물형 256px(최대 폭 320px),
  부드러운 알파 + FASTOCTREE 256색 매끈한 일러스트 규격.
"""
import argparse
import numpy as np
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / ".omo/asset-gen-tmp/portraits/out3"
DST = ROOT / "public/assets/shared/portraits"
EM = [
    "base", "smile", "happy", "content", "surprised", "embarrassed", "doubtful", "serious",
    "annoyed", "angry", "sad", "crying", "worried", "determined", "shy", "wink",
]

SPECS = {
    "pixel-hd": {"bust_h": 144, "full_tall_h": 288, "full_squat_h": 144, "full_max_w": 192, "colors": 128},
    "smooth": {"bust_h": 256, "full_tall_h": 512, "full_squat_h": 256, "full_max_w": 320, "colors": 256},
}


def clean(im: Image.Image) -> Image.Image:
    from scipy import ndimage
    a = np.array(im.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    mag = np.minimum(r, b) - g  # 분홍(#FF00FF) 성분
    al = np.where(al < 128, 0, 255)
    for _ in range(3):  # 가장자리 띠에서 분홍기 도는 칸만 벗긴다
        solid = al > 0
        edge = solid & ~ndimage.binary_erosion(solid)
        kill = edge & (mag > 40) & (r > 120) & (b > 120)
        if not kill.any():
            break
        al[kill] = 0
    lab, n = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    for i, s in enumerate(sizes, 1):
        if s <= 40:
            al[lab == i] = 0
    a[..., 3] = al
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def target_size_for(im: Image.Image, kind: str, style: str = "pixel-hd") -> tuple[int, int]:
    spec = SPECS[style]
    w, h = im.size
    if kind == "bust":
        th = spec["bust_h"]
        tw = max(1, int(round(w * (th / h))))
        return tw, th
    if h / max(1, w) >= 1.5:
        th = spec["full_tall_h"]
        tw = max(1, int(round(w * (th / h))))
    else:
        th = spec["full_squat_h"]
        tw = max(1, int(round(w * (th / h))))
        if tw > spec["full_max_w"]:
            tw = spec["full_max_w"]
            th = max(1, int(round(h * (tw / w))))
    return tw, th


def bake_portrait(im: Image.Image, kind: str, style: str = "pixel-hd") -> Image.Image:
    im = im.convert("RGBA")
    tw, th = target_size_for(im, kind, style)
    colors = SPECS[style]["colors"]
    if style == "smooth":
        if im.size != (tw, th):
            im = im.resize((tw, th), Image.Resampling.LANCZOS)
        return im.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    # pixel-hd: RGB bleed + BOX downsample + binary alpha + FASTOCTREE 128 colors
    arr = np.array(im)
    fg = arr[..., 3] >= 128
    rgb = arr[..., :3].copy()
    for _ in range(3):
        filled = rgb.copy()
        nfg = fg.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sfg = np.roll(np.roll(fg, dy, axis=0), dx, axis=1)
            srgb = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
            take = (~nfg) & sfg
            filled[take] = srgb[take]
            nfg |= take
        rgb, fg = filled, nfg
    rgb_s = Image.fromarray(rgb, "RGB").resize((tw, th), Image.Resampling.BOX)
    a_s = im.split()[3].resize((tw, th), Image.Resampling.BOX).point(lambda v: 255 if v >= 128 else 0)
    merged = Image.merge("RGBA", (*rgb_s.split(), a_s))
    return merged.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=["pixel-hd", "smooth"], default="pixel-hd")
    ap.add_argument("slugs", nargs="*")
    args = ap.parse_args()
    tot = 0
    n = 0
    slugs = args.slugs or sorted(p.name for p in SRC.iterdir() if p.is_dir())
    for s in slugs:
        stem = s.removesuffix("-expressions")
        d = DST / stem
        d.mkdir(parents=True, exist_ok=True)
        for k in ("full", "bust"):
            for e in EM:
                im = clean(Image.open(SRC / s / f"{k}-{e}.png"))
                out = bake_portrait(im, k, args.style)
                p = d / f"{k}-{e}.png"
                out.save(p, optimize=True)
                tot += p.stat().st_size
                n += 1
    print(n, "files", args.style, round(tot / 1e6, 1), "MB")
