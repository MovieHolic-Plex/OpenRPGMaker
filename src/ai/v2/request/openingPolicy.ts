// 오프닝 정책 — 생성형 이미지 유무만 본다. 조수 v2 프롬프트·도구 노출·검수의 유일 정본.
// 2026-11-30 하네스 걷기: 모델 이름 정규식으로 고성능/중간 등급을 나누던 것(HIGH_MODEL_PATTERN · resolveOpeningModelTier ·
// HIGH_ONLY_OPENING_TOOLS)을 지웠다 — 오너 결정 «똑똑한 모델만 쓴다». 모든 모델이 같은 오프닝 도구와 지시문을 받는다.
//   - 생성형 이미지는 필수가 아니라 보너스 업그레이드다: 이미지 제공자가 없어도 엔진 무대(author_opening_stage) +
//     map-view + 번들 파노라마/내장 FX + 타이포/그림책으로 100% 완결하고, 생성 가능할 때만 핵심 CG 1~2장을 선택 추가한다.

export interface OpeningAuthoringPolicy {
  readonly canGenerateImages: boolean;
  /** 생성형 오프닝 CG(generate_art target:"opening")를 선택 업그레이드로 안내할지. */
  readonly allowGeneratedOpeningCg: boolean;
}

export function resolveOpeningPolicy(options?: { readonly canGenerateImages?: boolean }): OpeningAuthoringPolicy {
  const canGenerateImages = options?.canGenerateImages === true;
  return { canGenerateImages, allowGeneratedOpeningCg: canGenerateImages };
}

/** gameCard 의 opening 한 줄 — 이미지 생성 가능 여부에 맞춰 바꾼다. */
export function openingGameCardLine(policy: OpeningAuthoringPolicy): string {
  const cgNote = policy.allowGeneratedOpeningCg
    ? " Image generation IS available: actively generate 2–4 bespoke story CGs matching THIS game's exact genre/setting via generate_art{target:'opening', prompt, style, referenceResourceId} (reuse shot 1's resourceId as referenceResourceId so all shots share one art style), then assemble them as key-cg/title-card shots in compose_opening. Only use nature panoramas if the story actually takes place outdoors/sky/sea."
    : " Image generation is unavailable in this run — do not call generate_art for opening; finish 100% with compose_opening (live map-tour, mood title-card, or fitting landscape parallax) and/or author_opening_stage.";
  return `  · Game-start opening: call compose_opening ONCE for full-bleed 480×270 cinematic shots (key-cg, map-tour, title-card, plus optional landscape parallax), and pair with author_opening_stage when people walk/talk on a real map; only use low-level animatic tools for custom tweaks; title is set_title_screen.${cgNote}`;
}

/** toolGroups 의 오프닝 전용 카드 — 이미지 생성 유무에 맞춘 실전 지시문. */
export function openingTierCard(policy: OpeningAuthoringPolicy): string {
  const imageRule = policy.allowGeneratedOpeningCg
    ? "· Bespoke opening CGs (image generation available): generate 2–4 story-specific key CGs with generate_art{target:'opening', prompt, style} matching THIS game's genre (noir/mystery/modern/medieval/eastern/sci-fi/fantasy — NEVER default to generic falling stars or night skies unless asked). Pass the first shot's resourceId as referenceResourceId on subsequent shots so every CG shares one cohesive art style & palette, then wire them into compose_opening's key-cg and title-card shots (full-color, zero 64-color quantization). If generation errors out, fall back smoothly to map-tour + mood title-card + author_opening_stage without stalling."
    : "· No image generation in this run: do NOT call generate_art. Complete the opening 100% with compose_opening (live map-tour, mood title-card, and fitting landscape parallax only when relevant) plus author_opening_stage.";
  return [
    "· Opening (use compose_opening first): build the full-bleed 480×270 cinematic sequence in ONE compose_opening{shots:[…], musicResourceId} call instead of 15 low-level calls. Match THIS game's exact genre using full-color key-cg (Ken Burns zoom/pan), live map-tour, genre-neutral title-card (with resourceId or mood), FX (rain/snow/sparks/dust/petals/shaft/glow/flash-hit/shake/tints — pick only what fits the scene), and bundled sfx (bell/gong/impact/magic/sword/hit).",
    "· Real-map walking/talking scene: pair compose_opening with author_opening_stage{mapId, x, y, beats} (skippable autorun cutscene on the real map with camera pan, NPC walk/talk, weather/particles, no letterbox when there are captions). Only use low-level animatic tools if adding custom tweaks on top of compose_opening.",
    imageRule,
  ].join("\n");
}
