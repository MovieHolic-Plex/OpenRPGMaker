"""out3 의 전신·흉상 → 저장소용: 분홍 테두리 제거, 여백 잘라내기, 256px 흉상 / 512px 전신 매끈한 일러스트 PNG.

2026-12-01 개편: 72px·20색 과도한 도트화(#5454) 대신 흉상은 높이 256px, 전신은 세로형 512px /
가로·동물형 256px(가로 최대 320px)의 매끈한 풀컬러 RGBA 일러스트 규격으로 통일한다.
"""
import sys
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

BUST_TARGET_H = 256
FULL_TALL_H = 512
FULL_SQUAT_H = 256
FULL_MAX_W = 320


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
    # 고립된 점(40칸 이하 덩이) 제거
    lab, n = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    for i, s in enumerate(sizes, 1):
        if s <= 40:
            al[lab == i] = 0
    a[..., 3] = al
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def target_size_for(im: Image.Image, kind: str) -> tuple[int, int]:
    w, h = im.size
    if kind == "bust":
        th = BUST_TARGET_H
        tw = max(1, int(round(w * (th / h))))
        return tw, th
    # full: 세로 비율 1.5 이상(인간형 전신)은 512px, 동물·슬라임 등은 256px(가로 최대 320px)
    if h / max(1, w) >= 1.5:
        th = FULL_TALL_H
        tw = max(1, int(round(w * (th / h))))
    else:
        th = FULL_SQUAT_H
        tw = max(1, int(round(w * (th / h))))
        if tw > FULL_MAX_W:
            tw = FULL_MAX_W
            th = max(1, int(round(h * (tw / w))))
    return tw, th


def resize_smooth(im: Image.Image, kind: str) -> Image.Image:
    im = im.convert("RGBA")
    tw, th = target_size_for(im, kind)
    if im.size != (tw, th):
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
    return im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


if __name__ == "__main__":
    tot = 0
    n = 0
    slugs = sys.argv[1:] or sorted(p.name for p in SRC.iterdir() if p.is_dir())
    for s in slugs:
        stem = s.removesuffix("-expressions")
        d = DST / stem
        d.mkdir(parents=True, exist_ok=True)
        for k in ("full", "bust"):
            for e in EM:
                im = clean(Image.open(SRC / s / f"{k}-{e}.png"))
                out = resize_smooth(im, k)
                p = d / f"{k}-{e}.png"
                out.save(p, optimize=True)
                tot += p.stat().st_size
                n += 1
    print(n, "files", round(tot / 1e6, 1), "MB")
