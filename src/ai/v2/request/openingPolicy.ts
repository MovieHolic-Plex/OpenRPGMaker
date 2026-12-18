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

/** gameCard 의 opening 한 줄 — 이미지 생성 가능 여부에 맞춰 바꾸고, 6대 오프닝 연출 패러다임을 고르게 안내한다. */
export function openingGameCardLine(policy: OpeningAuthoringPolicy): string {
  const cgNote = policy.allowGeneratedOpeningCg
    ? " Image generation IS available: for 2D/editorial/storybook/2.5D depth-mesh openings, generate 2–4 bespoke story CGs via generate_art{target:'opening', prompt, style?, referenceResourceId} (default 16-bit/32-bit pixel art unless another medium was requested; pass shot 1's resourceId as referenceResourceId for style unity). Never overwrite a compose_3d_opening sequence by calling compose_opening afterwards on the same target."
    : " Image generation is unavailable in this run — do not call generate_art for opening; finish 100% with compose_3d_opening, compose_opening (custom layers, thematic templates, live map-tour, mood title-card), make_opening_storybook, and/or author_opening_stage.";
  return "  · Game-start opening (choose the paradigm that best fits THIS story — do NOT repeat one default formula across every game): first call recommend_opening_engine{genre, setting, mood, stylePreference?} and pick from 6 distinct directing paradigms — "
    + "(A) 3D/2.5D Spatial Cinema via compose_3d_opening (5 engines: hd2d-diorama for classic village/fantasy JRPG, depth-mesh-25d for mythic/dark-fantasy/emotional 2.5D parallax CGs, ps1-retro-3d for cyberpunk/noir/horror, pixelated-3d for ocean/airship/steampunk vistas, voxel-baked-ao for fairy-tale/floating-island/SRPG), "
    + "(B) Thematic 2D Motion-Graphics & Freeform Composite via compose_opening (60 templates like sumi-ink-scroll/sword-slash-reveal for Murim/Joseon, stained-glass/tarot-spread/before-after for gothic/prophecy/ruin, tactical-map/long-march for war/chronicle, clockwork-gears/train-window for steampunk, split-panels/kinetic-beat/evidence-board for mystery/action, OR template:'custom' with clip masks + draw-on paths + Mode-7 ground + paper), "
    + "(C) Restrained Editorial / Anime Lyric OP via compose_opening (letterbox:0, cameraFocus subject tracking, editorialText vertical/serif negative-space typography, titleStyle:'airy-serif' — ideal for romance/youth/drama/literary stories), "
    + "(D) Live In-Map Stage Cutscene via author_opening_stage{mapId, x, y, beats} (real actors walk, emote, clash, and talk on the actual map before Seamless handoff — ideal for in-medias-res scenes, escape rooms, taverns, comedy, or historical towns), "
    + "(E) Interactive Page-Turn Storybook via make_opening_storybook (confirm-paced illustrated legend/folklore/diary pages), "
    + "(F) Match-Cut Hybrid (2–3 atmospheric compose_3d_opening or compose_opening shots with map-tour matchCut:true flowing directly into author_opening_stage); title is set_title_screen."
    + cgNote
    + "  · Cinema Ending (NEVER leave a flagship/True Ending as a bare 1-image HTML card when the opening was cinematic!): read_assistant_skill{id:'ending-sequence-directing'} and call compose_ending{endingId, shots:[2–5 cuts: aftermath CG, memory montage / live map-tour, wordless breathing cut, editorial vertical/serif lyric typography], afterCreditsShots?:[1 stinger cut], musicResourceId, skipEpilogueCard?:true} after define_ending so the finale matches the opening's craft."
    + "  · Romance / Dating-Sim CG Volume Standard (HARD RULE): any romance / visual-novel / dating-sim game MUST feature at least 50 unique bespoke 16:9 story CGs (`generate_art{target:'cg', referenceResourceId}` + `showPicture{recordInGallery:true}`) across daily life, per-heroine stage dates, gift reactions, conflicts/reconciliation, confessions, and distinct multi-ending / post-credits stinger cuts — NEVER recycle a handful of opening CGs across dates and endings.";
}

/** toolGroups 의 오프닝 전용 카드 — 이미지 생성 유무에 맞춘 다원화 실전 지시문. */
export function openingTierCard(policy: OpeningAuthoringPolicy): string {
  const imageRule = policy.allowGeneratedOpeningCg
    ? "· Bespoke opening CGs (image generation available): when your chosen paradigm uses illustrations (2D motion, editorial OP, depth-mesh-25d, or storybook), generate 2–4 story-specific key CGs with generate_art{target:'opening', prompt, style?} matching THIS game's exact era & setting (NEVER default to generic falling stars or stock skies unless asked). Default visual medium is 16-bit/32-bit pixel art unless the user requested watercolor/anime-cel/ink-wash/oil; reuse shot 1's resourceId as referenceResourceId across subsequent shots. If image generation fails, pivot cleanly to 3D spatial modules, custom vector/path/map-tour shots, or author_opening_stage."
    : "· No image generation in this run: do NOT call generate_art. Complete the opening 100% with compose_3d_opening (procedural/bundled 3D engines), compose_opening (custom vector/path layers, thematic templates, live map-tour, editorial title-card), make_opening_storybook, and/or author_opening_stage.";
  return [
    "· Editing an EXISTING opening (NOT generating from scratch): call get_opening first to inspect current scenes/settings, then make targeted edits with edit_opening{op:'update'|'append'|'insert'|'remove'|'move'|'settings', ...} or surgical animatic tools (upsert_opening_layer, remove_opening_layer, retime_opening_shot, set_opening_caption, animate_opening_camera, configure_opening_music), and verify with review_opening.",
    "· Choosing an opening method (avoid repetitive one-size-fits-all openings!): call recommend_opening_engine{genre, setting, mood, stylePreference?} and deliberately pick the best fit among 6 distinct paradigms rather than defaulting to key-cg→title-card or Western HD-2D every time:",
    "  1) 3D / 2.5D WebGL Spatial Cinema (compose_3d_opening) — hd2d-diorama (classic village/harbor JRPG), depth-mesh-25d (2.5D parallax displacement on bespoke CGs for mythic/dark-fantasy/chronicle/drama), ps1-retro-3d (cyberpunk/noir/horror), pixelated-3d (maritime/airship/steampunk vistas), voxel-baked-ao (fairy-tale/floating-island/shrine/SRPG).",
    "  2) Thematic 2D 60-Technique Motion & Custom Composite (compose_opening) — match cultural/genre craft: sumi-ink-scroll·ukiyo-waves·sword-slash-reveal (Joseon/Murim/Eastern), stained-glass·tarot-spread·blood-moon-eclipse·before-after (gothic/prophecy/time-travel), tactical-map·long-march (war/expedition), clockwork-gears·blueprint-spec·train-window (steampunk/mystery), crt-terminal·evidence-board·venetian-noir (sci-fi/detective), split-panels·kinetic-beat·party-lineup (ensemble/action), OR invent original shots with template:'custom' + layers[](clip masks, draw-on path curves, boil, Mode-7 ground, 9 paper textures).",
    "  3) Editorial / Anime Lyric OP (compose_opening) — letterbox:0, cameraFocus:{from,to}, editorialText:{text, writingMode:'auto', reveal:'glyph-fade', anchor}, one wordless breathing shot, and titleStyle:'airy-serif' for romance, youth, slice-of-life, and emotional drama.",
    "  4) Live In-Map Stage Cutscene (author_opening_stage{mapId, x, y, beats}) — start directly inside the built map with real character movement, camera pans, emotes, weather/lighting, and dialogue when the story begins in medias res (escape room, tavern incident, classroom morning, historical street).",
    "  5) Interactive Illustrated Storybook (make_opening_storybook) — confirm-paced page-turning legend, folklore, diary, or case-file prologue (4–7 pages) before gameplay.",
    "  6) Match-Cut Hybrid & Retro Pixel-Grid — pair a concise 2–3 shot compose_3d_opening or compose_opening (ending on map-tour with matchCut:true) with author_opening_stage so cinema dissolves right into live actors on the start map; use create_opening_animatic_shot(384×216) + set_opening_pixel_grid when true 8/16-bit quantized console retro is desired.",
    "· Verify animatic/3D shots with preview_opening_animatic at 2–3 timestamps and check pacing with review_opening.",
    "· Cinema-grade Endings (match the opening's craft!): read_assistant_skill{id:'ending-sequence-directing'} and call compose_ending{endingId, shots:[aftermath CG + memory montage / map-tour + silent breathing cut + editorial title], afterCreditsShots?:[stinger], musicResourceId, skipEpilogueCard:true} after define_ending instead of leaving a bare 1-image HTML card.",
    "· Romance / Dating-Sim CG Volume Standard (minimum 50+ unique CGs): for any romance/dating-sim/visual-novel game, author at least 50 unique 16:9 story CGs via generate_art{target:'cg', referenceResourceId} + showPicture{recordInGallery:true} across daily life, every heroine's stage dates, gift reactions, conflict/reconciliation, confessions, multi-endings, and stingers so the CG gallery is genuinely rich and never recycles opening stills.",
    imageRule,
  ].join("\n");
}
