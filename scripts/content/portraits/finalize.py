"""out3 의 전신·흉상 → 저장소용: 분홍 테두리 제거, 여백 잘라내기, 도트 격자 다운샘플 + 캐릭터 공용 팔레트 PNG.

2026-11-29 개편: 기존 128색 감색만 수행하던 방식은 ~900px 고해상도 애니 선화가 그대로 남아
도트 느낌이 사라졌다. 이제 흉상은 높이 72px(20색), 전신은 세로형 144px / 가로·동물형 84px(22색)로
실제 도트 격자에 맞추고, 한 캐릭터의 16표정이 같은 팔레트를 공유해 표정 전환 시 색 튐을 막는다.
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
PALETTE_SEED_EMOTIONS = ("base", "happy", "angry", "sad", "surprised", "shy", "crying")

BUST_TARGET_H = 72
BUST_COLORS = 20
FULL_TALL_H = 144
FULL_SQUAT_H = 84
FULL_MAX_W = 96
FULL_COLORS = 22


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
    # full: 세로 비율 1.5 이상(인간형 전신)은 144px, 동물·슬라임 등은 84px(가로 최대 96px)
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


def downsample_to_grid(im: Image.Image, kind: str) -> Image.Image:
    im = im.convert("RGBA")
    tw, th = target_size_for(im, kind)
    if im.size == (tw, th):
        arr = np.array(im)
        arr[..., 3] = np.where(arr[..., 3] >= 128, 255, 0)
        return Image.fromarray(arr, "RGBA")
    rgb_s = im.convert("RGB").resize((tw, th), Image.Resampling.BOX)
    a_s = im.split()[3].resize((tw, th), Image.Resampling.BOX).point(lambda v: 255 if v >= 128 else 0)
    return Image.merge("RGBA", (*rgb_s.split(), a_s))


def build_shared_palette(images: list[Image.Image], n_colors: int) -> np.ndarray:
    chunks = []
    for im in images:
        arr = np.array(im.convert("RGBA"))
        op = arr[..., :3][arr[..., 3] >= 128]
        if len(op):
            chunks.append(op)
    if not chunks:
        return np.array([[0, 0, 0]], dtype=np.int32)
    all_px = np.vstack(chunks)
    side = int(np.ceil(np.sqrt(len(all_px))))
    pad = side * side - len(all_px)
    padded = np.vstack([all_px, np.repeat(all_px[:1], pad, axis=0)]) if pad > 0 else all_px
    strip = Image.fromarray(padded.reshape(side, side, 3), "RGB")
    q = strip.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return np.array(q.getpalette()[: n_colors * 3], dtype=np.int32).reshape(-1, 3)


def apply_palette(im: Image.Image, palette: np.ndarray) -> Image.Image:
    arr = np.array(im.convert("RGBA"))
    mask = arr[..., 3] >= 128
    op = arr[..., :3][mask].astype(np.int32)
    out = np.zeros_like(arr)
    if len(op):
        diff = op[:, None, :] - palette[None, :, :]
        dist = 2 * diff[:, :, 0] ** 2 + 4 * diff[:, :, 1] ** 2 + 3 * diff[:, :, 2] ** 2
        idx = np.argmin(dist, axis=1)
        out[mask, :3] = palette[idx].astype(np.uint8)
        out[mask, 3] = 255
    return Image.fromarray(out, "RGBA")


if __name__ == "__main__":
    tot = 0
    n = 0
    slugs = sys.argv[1:] or sorted(p.name for p in SRC.iterdir() if p.is_dir())
    for s in slugs:
        stem = s.removesuffix("-expressions")
        d = DST / stem
        d.mkdir(parents=True, exist_ok=True)
        for k, nc in (("full", FULL_COLORS), ("bust", BUST_COLORS)):
            resized = {e: downsample_to_grid(clean(Image.open(SRC / s / f"{k}-{e}.png")), k) for e in EM}
            seeds = [resized[e] for e in PALETTE_SEED_EMOTIONS if e in resized]
            pal = build_shared_palette(seeds, nc)
            for e, im in resized.items():
                out = apply_palette(im, pal)
                p = d / f"{k}-{e}.png"
                out.save(p, optimize=True)
                tot += p.stat().st_size
                n += 1
    print(n, "files", round(tot / 1e6, 1), "MB")
