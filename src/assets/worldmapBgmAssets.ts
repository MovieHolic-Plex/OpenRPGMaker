/**
 * 월드맵 전용 OST. 악보는 scripts/content/render-worldmap-bgm.mts 에 있고,
 * 음원은 src/assets/originalMusic.ts(내장 합성, 샘플·외부 모델 없음)로 구운 루프 ogg 다.
 * Lyria 곡(oprnBgmAssets.ts)과 라이선스를 섞지 않는다. 조건은 public/assets/oprn-worldmap-bgm/LICENSE.txt.
 */
export const WORLDMAP_BGM_CREDIT = "Music: OPRN world-map BGM (original score, built-in synthesizer)";

export type WorldmapBgmAsset = {
  readonly id: string;
  readonly name: string;
  readonly path: string;
  readonly kind: "music";
  readonly mood: string;
  readonly brief: string;
};

const track = (slug: string, name: string, mood: string, brief: string): WorldmapBgmAsset => ({
  id: `oprn-bgm-${slug}`,
  name: `${name} (월드맵)`,
  path: `assets/oprn-worldmap-bgm/${slug}.ogg`,
  kind: "music",
  mood,
  brief,
});

export const WORLDMAP_BGM_ASSETS: readonly WorldmapBgmAsset[] = [
  track("world-field", "모험의 초원", "모험·들판", "밝은 들판을 걸어 가는 모험 월드맵. 플루트 주선율, 가벼운 북."),
  track("world-plains", "잔잔한 들판", "잔잔한 평원", "바람만 있는 평원. 느린 피아노와 현, 북은 거의 없다."),
  track("world-snow", "눈 덮인 길", "설원", "눈 위를 걷는 높은 벨과 가느다란 플루트."),
  track("world-desert", "모래 바람", "사막", "마른 리듬의 사막 항로. 플럭과 낮은 베이스."),
  track("world-ocean", "푸른 항로", "바다·항해", "배 위에서 수평선을 보는 느린 흔들림."),
  track("world-sky", "하늘 배", "비행선·하늘", "구름 위를 빨리 가는 비행선. 벨과 높은 플루트."),
  track("world-night", "별빛 대륙", "밤", "별이 뜬 대륙. 짧은 피아노 음과 낮은 현."),
  track("world-ruin", "무너진 세계", "폐허·어둠", "무너진 세계의 낮은 현과 드문 북."),
  track("world-ending", "마지막 여정", "엔딩 시대", "이야기가 끝나 가는 대륙. 느리고 따뜻한 피아노."),
  track("world-home", "고향의 하늘", "고향", "출발한 마을이 보이는 고향 월드맵. 익숙한 피아노와 플루트."),
  track("world-forest", "숲 너머 길", "숲길", "나무 사이로 이어지는 길. 플럭 반주와 플루트."),
  track("world-frontier", "황혼의 국경", "황혼·국경", "해가 지는 국경. 낮은 현과 먼 플루트."),
];

/** 곡을 지정하지 않은 월드맵이 처음 트는 곡. */
export const WORLD_MAP_DEFAULT_BGM_ID = "oprn-bgm-world-field";

export const WORLD_MAP_BGM_FADE_MS = 400;

export function worldMapDefaultBgm(): { mode: "custom"; resourceId: string; fadeInMs: number } {
  return { mode: "custom", resourceId: WORLD_MAP_DEFAULT_BGM_ID, fadeInMs: WORLD_MAP_BGM_FADE_MS };
}

export function resolveWorldmapBgmAssetUrl(resourceId: string): string | null {
  const asset = WORLDMAP_BGM_ASSETS.find((entry) => entry.id === resourceId);
  return asset ? `/${asset.path}` : null;
}
