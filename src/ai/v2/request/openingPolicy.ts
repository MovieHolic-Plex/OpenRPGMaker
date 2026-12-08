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
    ? " Image generation IS available: when using the 2D path (compose_opening) or 2.5D depth path (compose_3d_opening with engine:'depth-mesh-25d'), actively generate 2–4 bespoke story CGs matching THIS game's exact genre/setting via generate_art{target:'opening', prompt, style?, referenceResourceId} — DEFAULT TO PIXEL ART (omit style or pass a genre-matched 16-bit/32-bit pixel-art style so CGs harmonize with the pixel-art game maps & sprites; only use watercolor/oil/anime-cel/photoreal when the user explicitly requests that style). Reuse shot 1's resourceId as referenceResourceId so all shots share one art style. Do NOT call compose_opening after compose_3d_opening on the same opening target (each replaces system.opening)."
    : " Image generation is unavailable in this run — do not call generate_art for opening; finish 100% with compose_3d_opening (for 3D engines) OR compose_opening (for the 2D path: custom shots, live map-tour, mood title-card, or fitting landscape parallax) and/or author_opening_stage.";
  return `  · Game-start opening (5 Core Engines): pick ONE engine for this game's genre via recommend_opening_engine — (1) hd2d-diorama (classic JRPG/fantasy/village using real OPRN assets + sunrise + water reflection), (2) 2d-animatic (14 archetypes + 60 techniques + clean pixel CG / optional depth-mesh-25d for VN/mystery/drama), (3) ps1-retro-3d (cyberpunk/noir/horror/sci-fi with affine UV + Gouraud), (4) pixelated-3d (ocean/archipelago/adventure with RenderPixelatedPass + airship), (5) voxel-baked-ao (fairy-tale/floating-island/shrine/SRPG with 8x micro-voxel + baked AO). Author 3D/2.5D engines ONLY with compose_3d_opening, OR author 2D timelines ONLY with compose_opening (matching playResolution — never overwrite a 3D opening with compose_opening), and pair with author_opening_stage when people walk/talk on a real map; title is set_title_screen.${cgNote}`;
}

/** toolGroups 의 오프닝 전용 카드 — 이미지 생성 유무에 맞춘 실전 지시문. */
export function openingTierCard(policy: OpeningAuthoringPolicy): string {
  const imageRule = policy.allowGeneratedOpeningCg
    ? "· Bespoke opening CGs (image generation available): generate 2–4 story-specific key CGs with generate_art{target:'opening', prompt, style?} matching THIS game's genre (noir/mystery/modern/medieval/eastern/sci-fi/fantasy — NEVER default to generic falling stars or night skies unless asked). DEFAULT VISUAL MEDIUM IS PIXEL ART: unless the user explicitly asks for another medium (anime cel, watercolor, ink wash, oil painting, photoreal), omit style or pass a genre-tuned 16-bit/32-bit pixel-art style (e.g. 'rainy noir 32-bit pixel art', 'warm sunlit 16-bit JRPG pixel art', 'moody dark-fantasy 16-bit pixel art') so opening/title/ending CGs blend seamlessly with the pixel-art game maps & sprites. Pass the first shot's resourceId as referenceResourceId on subsequent shots so every CG shares one cohesive palette & pixel craft. If generation errors out, fall back smoothly to map-tour + mood title-card + author_opening_stage without stalling."
    : "· No image generation in this run: do NOT call generate_art. Complete the opening 100% with compose_opening (live map-tour, mood title-card, and fitting landscape parallax only when relevant) plus author_opening_stage.";
  return [
    "· Editing an EXISTING opening (NOT generating from scratch): call get_opening first to inspect current scenes/settings, then make targeted edits with edit_opening{op:'update'|'append'|'insert'|'remove'|'move'|'settings', ...} (partial scene patches preserve unchanged fields) or surgical animatic tools (upsert_opening_layer, remove_opening_layer, retime_opening_shot, set_opening_caption, animate_opening_camera, configure_opening_music), and verify with review_opening. Only call compose_opening / compose_3d_opening when creating a new full cinematic opening or explicitly replacing the whole sequence.",
    "· Creating a NEW opening (use compose_opening / compose_3d_opening): call recommend_opening_engine{genre, setting, mood, stylePreference?} to match this game to the best of the 5 Core Engines × 14 2D Archetypes × 60 Techniques — (1) hd2d-diorama (real OPRN buildings/trees/props + FantasyPeople actors + live sunrise + Fresnel water reflections + circular bokeh DoF — classic fantasy/medieval/village JRPG), (2) 2d-animatic (compose_opening with 14 archetypes & 60 techniques + optional depth-mesh-25d — VN/romance/mystery/drama), (3) ps1-retro-3d (affine UV + Gouraud + vertex snap + monorail/towers — cyberpunk/noir/horror/sci-fi), (4) pixelated-3d (320×180 RenderPixelatedPass + texel snap + lighthouse/airship — open-world/ocean/archipelago adventure), (5) voxel-baked-ao (8× Ultra-HD micro-voxel + bevel + 4-level baked AO + sky-galleon — fairy-tale/floating-island/shrine/SRPG).",
    "· Authoring: build 2D timelines in ONE compose_opening{shots:[…], musicResourceId, width?, height?, pixelGrid?, vignette?, grain?} call (stage dimensions automatically match playResolution: 4:3, 16:9, portrait, square), OR build 3D/2.5D openings in ONE declarative compose_3d_opening{spec:{engine, title, subtitle, placements/modules, shots}, musicResourceId} call and inspect via preview_opening_animatic at 2–3 timestamps.",
    "· Creative freedom (do NOT lock into fixed templates): invent original, game-specific visual shots with template:'custom' + layers[] using any combination of generated CGs + 11 composable engine primitives (polygon/rect clip masks, progressive draw-on path curves/glyphs/cracks, hand-drawn boil, sticker outline, back-out bounce keys, 9 paper substrates, 7 Mode-7 perspective grounds, CRT scanlines/glitch, particles, glow, shaft, cinematic/ink/neon typography). Treat the 60 catalog templates (key-cg, diorama, before-after, living-still, split-panels, kinetic-beat, map-tour, title-card, sumi-ink-scroll, crt-terminal, clockwork-gears, ocean-voyage, polaroid-memory, etc.) as optional inspirations & fast starting blocks that you can freely remix with extraLayers[], story-specific labels[], paper, ground, scanlines, background, and camera.",
    "· Real-map walking/talking scene: pair compose_opening with author_opening_stage{mapId, x, y, beats} (skippable autorun cutscene on the real map with camera pan, NPC walk/talk, weather/particles, no letterbox when there are captions). Use low-level animatic tools (upsert_opening_layer, animate_opening_camera, etc.) for surgical follow-up edits.",
    imageRule,
  ].join("\n");
}
