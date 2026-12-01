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
    ? " Image generation IS available: actively generate 2–4 bespoke story CGs matching THIS game's exact genre/setting via generate_art{target:'opening', prompt, style?, referenceResourceId} — DEFAULT TO PIXEL ART (omit style or pass a genre-matched 16-bit/32-bit pixel-art style so CGs harmonize with the pixel-art game maps & sprites; only use watercolor/oil/anime-cel/photoreal when the user explicitly requests that style). Reuse shot 1's resourceId as referenceResourceId so all shots share one art style, then compose them in compose_opening (custom shots, key-cg, title-card, etc.)."
    : " Image generation is unavailable in this run — do not call generate_art for opening; finish 100% with compose_opening (custom shots, live map-tour, mood title-card, or fitting landscape parallax) and/or author_opening_stage.";
  return `  · Game-start opening: call compose_opening ONCE matching the project's playResolution (4:3, 16:9, portrait, or custom width×height), mixing original template:'custom' shots with catalog inspirations freely, and pair with author_opening_stage when people walk/talk on a real map; title is set_title_screen.${cgNote}`;
}

/** toolGroups 의 오프닝 전용 카드 — 이미지 생성 유무에 맞춘 실전 지시문. */
export function openingTierCard(policy: OpeningAuthoringPolicy): string {
  const imageRule = policy.allowGeneratedOpeningCg
    ? "· Bespoke opening CGs (image generation available): generate 2–4 story-specific key CGs with generate_art{target:'opening', prompt, style?} matching THIS game's genre (noir/mystery/modern/medieval/eastern/sci-fi/fantasy — NEVER default to generic falling stars or night skies unless asked). DEFAULT VISUAL MEDIUM IS PIXEL ART: unless the user explicitly asks for another medium (anime cel, watercolor, ink wash, oil painting, photoreal), omit style or pass a genre-tuned 16-bit/32-bit pixel-art style (e.g. 'rainy noir 32-bit pixel art', 'warm sunlit 16-bit JRPG pixel art', 'moody dark-fantasy 16-bit pixel art') so opening/title/ending CGs blend seamlessly with the pixel-art game maps & sprites. Pass the first shot's resourceId as referenceResourceId on subsequent shots so every CG shares one cohesive palette & pixel craft. If generation errors out, fall back smoothly to map-tour + mood title-card + author_opening_stage without stalling."
    : "· No image generation in this run: do NOT call generate_art. Complete the opening 100% with compose_opening (live map-tour, mood title-card, and fitting landscape parallax only when relevant) plus author_opening_stage.";
  return [
    "· Opening (use compose_opening first): build the opening sequence in ONE compose_opening{shots:[…], musicResourceId, width?, height?, pixelGrid?, vignette?, grain?} call. Stage dimensions automatically match the project's playResolution (4:3 320×240/640×480/1024×768, 16:9 480×270/1280×720/1920×1080, portrait, square — never assume 480×270 only; pass width/height or pixelGrid when the game calls for it).",
    "· Creative freedom (do NOT lock into fixed templates): invent original, game-specific visual shots with template:'custom' + layers[] using any combination of generated CGs + 11 composable engine primitives (polygon/rect clip masks, progressive draw-on path curves/glyphs/cracks, hand-drawn boil, sticker outline, back-out bounce keys, 9 paper substrates, 7 Mode-7 perspective grounds, CRT scanlines/glitch, particles, glow, shaft, cinematic/ink/neon typography). Treat the 60 catalog templates (key-cg, diorama, before-after, living-still, split-panels, kinetic-beat, map-tour, title-card, sumi-ink-scroll, crt-terminal, clockwork-gears, ocean-voyage, polaroid-memory, etc.) as optional inspirations & fast starting blocks that you can freely remix with extraLayers[], story-specific labels[], paper, ground, scanlines, background, and camera.",
    "· Real-map walking/talking scene: pair compose_opening with author_opening_stage{mapId, x, y, beats} (skippable autorun cutscene on the real map with camera pan, NPC walk/talk, weather/particles, no letterbox when there are captions). Use low-level animatic tools (upsert_opening_layer, animate_opening_camera, etc.) for surgical follow-up edits.",
    imageRule,
  ].join("\n");
}
