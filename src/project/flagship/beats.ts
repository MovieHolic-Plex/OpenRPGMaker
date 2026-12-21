import type { NewProjectChoiceId } from "@/editor/newProjectChoices";
import type { FlagshipBeat, FlagshipBeatManifest, FlagshipDemoId, FlagshipStyleLock } from "./types";

export const BANNED_IP_PROPER_NOUNS = [
  "마르",
  "루카",
  "트루스",
  "가르디아",
  "그랜드리온",
  "라보스",
  "케프카",
  "울트로스",
  "블랙잭",
  "포켓몬",
  "피카츄",
] as const;

export const CHRONO_BELL_STYLE_LOCK: FlagshipStyleLock = {
  demoId: "chrono-bell",
  presetId: "adventure-jrpg",
  resolution: { width: 480, height: 270 },
  cameraZoom: 1,
  dialogueStyle: "pixel-cinematic",
  allowedTilesetIds: [
    "beodeul_city",
    "atlas_biome_interior",
    "sf_station",
  ],
  allowedCharsetPrefixes: ["easyrpg-charset-", "tex_easyrpg_charset_", "oprn-charset-heroes"],
  allowedPortraitPrefixes: ["shared-", "oprn_fallen_star_"],
  bannedProperNouns: BANNED_IP_PROPER_NOUNS,
} as const;

export const EMERALD_CROWN_STYLE_LOCK: FlagshipStyleLock = {
  demoId: "emerald-crown",
  presetId: "monster-collect",
  resolution: { width: 1280, height: 720 },
  cameraZoom: 3,
  dialogueStyle: "handheld",
  allowedTilesetIds: [
    "monster_overworld",
    "monster_wild",
    "monster_coast",
    "monster_climate",
    "monster_rooms",
    "monster_dungeon",
    "monster_gyms",
  ],
  allowedCharsetPrefixes: [
    "oprn-charset-scarloxy-",
    "tex_oprn_charset_scarloxy_",
    "oprn-charset-harness-monster",
    "tex_oprn_charset_harness_monster",
    "oprn-charset-dawning-skybirds",
    "tex_oprn_charset_dawning_skybirds",
  ],
  allowedPortraitPrefixes: ["oprn_emerald_", "harness-monster-", "mx_art_", "shared-sc-"],
  bannedProperNouns: BANNED_IP_PROPER_NOUNS,
} as const;

export const FESTIVAL_HEART_STYLE_LOCK: FlagshipStyleLock = {
  demoId: "festival-heart",
  presetId: "story-cutscene",
  resolution: { width: 1280, height: 720 },
  cameraZoom: 3,
  dialogueStyle: "cinematic-bust-veil",
  allowedTilesetIds: [
    "modern_campus",
    "modern_city",
  ],
  allowedCharsetPrefixes: [
    "oprn-charset-festival-heart",
    "fh_walk_",
    "oprn-charset-modern-city",
    "tex_oprn_charset_modern_city",
    "easyrpg-charset-animal",
    "tex_easyrpg_charset_animal",
  ],
  allowedPortraitPrefixes: [
    "fh_bust_",
    "fh_cg_",
  ],
  bannedProperNouns: BANNED_IP_PROPER_NOUNS,
} as const;

export const FLAGSHIP_STYLE_LOCKS: Readonly<Record<FlagshipDemoId, FlagshipStyleLock>> = {
  "chrono-bell": CHRONO_BELL_STYLE_LOCK,
  "emerald-crown": EMERALD_CROWN_STYLE_LOCK,
  "festival-heart": FESTIVAL_HEART_STYLE_LOCK,
} as const;

export const CHRONO_BELL_BEATS: readonly FlagshipBeat[] = [
  {
    id: "cb_beat_00_opening",
    atMinute: 0,
    act: "0막 · 5컷 도트 애니메틱 오프닝",
    mapKey: "opening_stage_480x270",
    sceneTitle: "밤의 왕도 → 하늘을 가로지른 별 → 천문대의 하넬 → 숲의 은빛 알 → 심문관 입성",
    playerFeel: "게임 화면과 같은 480×270 무대에서 게임 맵을 1:1 로 구운 배경 위에 1배 캐릭터 칩이 걷고, 별똥별·추락 섬광·관의 빛은 빛 효과로 그린다. 자막은 컷에 보이는 것만 말한다.",
    mechanics: ["buildFallenStarOpening", "validateOpeningAnimatic"],
    sharedAssets: ["oprn_fallen_star_art_title", "oprn_fallen_star_art_town", "oprn_fallen_star_art_fall", "oprn_fallen_star_art_observatory", "oprn_fallen_star_art_crash", "oprn_fallen_star_art_morning", "oprn_fallen_star_art_town-street"],
  },
  {
    id: "cb_beat_01_astel",
    atMinute: 1,
    act: "1막 1장 · 왕도 아스텔 · 별빛 천문대",
    mapKey: "fs_hub",
    sceneTitle: "심문관의 포고와 하넬의 부탁",
    playerFeel: "광장에서 심문관 발렌의 포고를 듣고, 천문대장 하넬에게서 북쪽 숲에 떨어진 별을 먼저 찾아 달라는 부탁을 받는다. 망원경으로 숲 위 연기를 본다.",
    mechanics: ["author_jrpg_chapter", "script_cutscene", "create_quest"],
    sharedAssets: ["beodeul_city", "atlas_biome_interior"],
  },
  {
    id: "cb_beat_02_forest",
    atMinute: 4,
    act: "1막 2장 · 속삭이는 숲 · 추락지",
    mapKey: "fs_forest",
    sceneTitle: "숲지기 브람 · 풀숲 조우 · 은빛 알의 세 단계 수수께끼 · 이리스 합류",
    playerFeel: "숲길 풀숲에서 숲짐승과 싸우며 북쪽 끝 그을린 공터에 닿고, 관 표면 무늬 순서·『살아 있는 손』·겁먹은 목소리에 답하는 세 단계를 풀면 이리스가 깨어나 파티에 든다.",
    mechanics: ["author_wild_route", "choices", "changeParty", "encounterTable"],
    sharedAssets: ["beodeul_city", "sf_station"],
  },
  {
    id: "cb_beat_03_vault",
    atMinute: 10,
    act: "1막 3장 · 천문대 지하 · 옛 별지기의 방",
    mapKey: "fs_vault",
    sceneTitle: "별빛 열쇠로 연 뚜껑문 · 화로 점화 순서 · 지하 던전",
    playerFeel: "관에서 얻은 별빛 열쇠로 천문대 바닥 뚜껑문을 열고, 네 화로를 바른 순서로 밝혀 문을 연 뒤 옛 별지기의 방으로 내려간다.",
    mechanics: ["author_map_puzzle", "changeTile", "lock"],
    sharedAssets: ["atlas_biome_interior", "beodeul_city"],
  },
  {
    id: "cb_beat_04_valen",
    atMinute: 15,
    act: "1막 최종장 · 심문관 발렌 결전 · 제1막 엔딩",
    mapKey: "fs_vault",
    sceneTitle: "발렌과 별지기의 수호상 · 렌즈의 신호 · 북쪽의 답",
    playerFeel: "렌즈 앞에서 발렌과 수호상을 쓰러뜨리면 이리스가 신호를 보내 북쪽에서 답을 받는다. 하넬에게 알리면 제1막이 끝난다.",
    mechanics: ["battleProcessing", "define_ending", "triggerEnding"],
    sharedAssets: ["charset-battler-fs-valen", "generated-enemy-golem-crystal"],
  },
] as const;

export const EMERALD_CROWN_BEATS: readonly FlagshipBeat[] = [
  {
    id: "ec_beat_00_opening",
    atMinute: 0,
    act: "0막 · 6컷 2× 픽셀 오프닝",
    mapKey: "emerald_opening_480x320",
    sceneTitle: "물결항구 → 한별 박사 소개 → 스타터 무대 → 솔바람 체육관 VS → 모험 출발",
    playerFeel: "480×320 무대에서 캠페인 실제 맵 배경과 2배 정수 도트 캐릭터·몬스터, 바닷새 무리가 6컷 애니메틱으로 이어진다.",
    mechanics: ["configureEmeraldMonsterOpening", "emeraldOpeningShot"],
    sharedAssets: ["oprn_emerald_opening_dawn", "oprn_emerald_opening_route", "oprn_emerald_opening_lab", "oprn_emerald_opening_stage", "oprn_emerald_opening_gym", "oprn_emerald_opening_town", "oprn-charset-dawning-skybirds"],
  },
  {
    id: "ec_beat_01_home_to_lab",
    atMinute: 1.5,
    act: "1막 · 물결항구 내 방 2F → 우리 집 1F → 물결항구 → 한별 연구소",
    mapKey: "ah_orbis_lab",
    sceneTitle: "토리프·숯꼬미·아가핀 3스타터 선택 & 상성 카운터 라이벌 나루 1차전",
    playerFeel: "엄마에게 러닝 슈즈를 받아 물결항구 한별 연구소에서 첫 파트너와 도감을 받고, 주인공 스타터 약점을 찌르는 나루와 첫 배틀을 치른다.",
    mechanics: ["starterChoiceCommands", "battleProcessing", "transfer"],
    sharedAssets: ["monster_rooms", "monster_overworld", "harness-monster-leafling-front", "harness-monster-sparkit-front", "harness-monster-aqualing-front"],
  },
  {
    id: "ec_beat_02_route1_and_grove_town",
    atMinute: 6,
    act: "2막 · 1번 도로 바람언덕 → 솔바람 마을 → 반딧불 숲",
    mapKey: "ah_route1",
    sceneTitle: "풀숲 야생 포획 · 이클립스단 조무래기 조우 · 나루 2차 스파링",
    playerFeel: "1번 도로 풀숲에서 야생 몬스터를 잡고 이클립스단 조무래기를 혼낸 뒤, 솔바람 마을 몬스터 센터·PC 보관함과 반딧불 숲에서 전력을 키운다.",
    mechanics: ["encounterTable", "monsterCenterCommands", "shop"],
    sharedAssets: ["monster_overworld", "monster_wild", "harness-monster-pipbug-front"],
  },
  {
    id: "ec_beat_03_gym_vine_puzzle",
    atMinute: 11,
    act: "3막 · 솔바람 체육관 2단 덩굴 퍼즐 & 관장 유림전",
    mapKey: "ah_silvana_gym",
    sceneTitle: "덩굴 스위치 + 가시 덤불 changeTile 개방 & 리프 배지 수여식",
    playerFeel: "덩굴 스위치와 가시 덤불을 차례로 열어 관장 유림을 이기면 리프 배지 수여 연출과 복종 Lv30 해금이 펼쳐진다.",
    mechanics: ["changeTile", "battleProcessing", "badgeAwardCommands"],
    sharedAssets: ["monster_gyms", "oprn_emerald_trainer_leader_grass"],
  },
  {
    id: "ec_beat_04_emerald_cave_finale",
    atMinute: 14,
    act: "4막 · 파도 동굴 → 하늘곶 유적 결전 & 엔딩",
    mapKey: "ah_starlight_shrine",
    sceneTitle: "이클립스단 단장 무영 → 등대 복구 & 아스트록 강림 → 나루 진화 에이스 최종전",
    playerFeel: "리프 배지로 열린 파도 동굴 너머 하늘곶 유적에서 이클립스단 단장 무영을 꺾고, 진화한 카운터 스타터를 꺼낸 나루와 마지막 승부를 겨뤄 엔딩에 도달한다.",
    mechanics: ["battleProcessing", "checkpointSave", "triggerEnding"],
    sharedAssets: ["monster_dungeon", "harness-monster-grovewarden-front"],
  },
] as const;

export const FESTIVAL_HEART_BEATS: readonly FlagshipBeat[] = [
  {
    id: "fh_beat_00_opening",
    atMinute: 0,
    act: "0막 · 5컷 도트 오프닝 & D-7 교실 난입",
    mapKey: "fh_classroom",
    sceneTitle: "가을 불꽃 D-7 → 한유나 5만 원 예산 봉투 난입 → 축제 기획부실 아지트 결성",
    playerFeel: "첫 60초 안에 이름 입력(선택) 후 유나가 교실에 뛰어들어 예산 봉투를 떠안기고, 부실에서 도현·소라·민재와 만나 곧장 자유 탐험을 시작한다.",
    mechanics: ["enterHeroName", "transfer", "locationBanner", "changeFace"],
    sharedAssets: ["modern_campus", "fh_cg_title", "fh_bust_yuna_surprised"],
  },
  {
    id: "fh_beat_01_minigames",
    atMinute: 3,
    act: "1막 · 7일 × 3슬롯 자유 행동 & 3대 네이티브 미니게임",
    mapKey: "fh_cafe",
    sceneTitle: "카페 라떼아트(센스↑) · 옥상 기타 리듬(용기↑) · 부실 포스터 검수(배려↑) · 교실 서류 정리",
    playerFeel: "학교와 번화가를 오가며 3종 네이티브 미니게임과 핫스팟으로 스탯·용돈·축제 준비도를 올리고, 부실 벽에 포스터가 걸리는 changeTile 변화를 체감한다.",
    mechanics: ["actionGauge", "Timed Choice", "inspectHotspot", "changeTile"],
    sharedAssets: ["modern_campus", "modern_city"],
  },
  {
    id: "fh_beat_02_gifts_and_schedule",
    atMinute: 7,
    act: "2막 · 24시 편의점 선물 숍 & 시간대별 NPC 스케줄",
    mapKey: "fh_konbini",
    sceneTitle: "딸기 산도 · 참치마요 삼각김밥 · 빈티지 기타 피크 맞춤 선물 & 5표정 흉상 반응",
    playerFeel: "시간대(아침/방과후/저녁/밤)에 따라 달라지는 4인의 동선을 쫓아가 맞춤 선물을 건네며 64×64 5표정 도트 흉상 반응을 본다.",
    mechanics: ["shop", "presentItem", "changeFriendship", "npcSchedule"],
    sharedAssets: ["modern_city", "fh_bust_yuna_blush", "fh_bust_dohyun_blush", "fh_bust_sora_blush"],
  },
  {
    id: "fh_beat_03_d4_jealousy",
    atMinute: 11,
    act: "3막 · D-4 저녁 6시 더블부킹 질투 클라이맥스",
    mapKey: "fh_clubroom",
    sceneTitle: "두 사람 동시 초대 충돌 & D-5~D-6 진심 사과 + 최애 선물 회복 루트",
    playerFeel: "두 명 이상과 가까워지면 D-4 저녁 6시 약속이 충돌해 삐진 표정(bust-sad)이 뜨고, 다음 날 최애 선물과 진심 사과로 화해하며 호감이 반등한다.",
    mechanics: ["choices", "fork", "changeFace", "changeFriendship"],
    sharedAssets: ["modern_campus", "fh_bust_sora_sad", "fh_bust_minjae_surprised"],
  },
  {
    id: "fh_beat_04_dday_endings",
    atMinute: 15,
    act: "4막 · D-DAY 강변 불꽃놀이 클라이맥스 & 6종 멀티 엔딩",
    mapKey: "fh_riverpark",
    sceneTitle: "강변 야시장 부스·등불 점등(changeTile) → 불꽃 아래 고백 → 6종 엔딩 & 추억 앨범 해금",
    playerFeel: "준비도에 따라 야시장 노점과 등불이 켜진 강변 불꽃공원에서 고백을 선택해 유나·도현·소라 트루 엔딩, 우정·노멀·솔로 6종 엔딩과 VN 갤러리 CG를 해금한다.",
    mechanics: ["changeTile", "showPicture", "triggerEnding", "oprnVnExtras"],
    sharedAssets: ["modern_city", "fh_cg_yuna", "fh_cg_dohyun", "fh_cg_sora", "fh_cg_group"],
  },
] as const;

export const FLAGSHIP_BEAT_MANIFESTS: Readonly<Record<FlagshipDemoId, FlagshipBeatManifest>> = {
  "chrono-bell": {
    id: "chrono-bell",
    title: "폴른 스타: 떨어진 별",
    subtitle: "중세 마법 판타지 JRPG · 별에서 온 소녀를 집에 보내는 여정 제1막",
    genreChoiceId: "adventure-jrpg",
    targetMinutes: 20,
    mapCount: 5,
    endingCount: 1,
    releaseOrder: 2,
    priorityRank: 1,
    summary: "왕도 아스텔의 견습 별지기 카엘과 마도학자 엘레나가 북쪽 숲에 떨어진 별을 찾아가, 그 안에서 깨어난 기계 소녀 이리스를 만난다. 하늘에서 온 것을 모두 거두려는 심문관 발렌보다 먼저 천문대 지하의 옛 렌즈로 이리스의 집에 신호를 보내는 중세 마법 판타지 JRPG 제1막.",
    thumb: "/assets/generated/welcome/slide-04.png",
    cast: [
      { id: "actor_hero", name: "카엘", role: "주인공 · 견습 별지기", assetId: "easyrpg-charset-actor1" },
      { id: "actor_fs_elena", name: "엘레나", role: "마도학자 · 카엘의 동료", assetId: "easyrpg-charset-actor1" },
      { id: "actor_fs_iris", name: "이리스", role: "별에서 온 기계 소녀", assetId: "easyrpg-charset-actor4" },
      { id: "npc_fs_hanel", name: "하넬", role: "천문대장", assetId: "easyrpg-charset-people3" },
      { id: "npc_fs_bram", name: "브람", role: "숲지기", assetId: "easyrpg-charset-actor2" },
      { id: "enemy_fs_valen", name: "심문관 발렌", role: "제1막 보스", assetId: "charset-battler-fs-valen" },
      { id: "enemy_fs_guardian", name: "별지기의 수호상", role: "제1막 보스와 함께 깨어나는 수호상", assetId: "generated-enemy-golem-crystal" },
    ],
    beats: CHRONO_BELL_BEATS,
    styleLock: CHRONO_BELL_STYLE_LOCK,
  },
  "emerald-crown": {
    id: "emerald-crown",
    title: "아스트라 호라이즌",
    subtitle: "물결항구에서 출발해 배지와 라이벌전에 도전하는 정통 몬스터 수집 RPG",
    genreChoiceId: "monster-collect",
    targetMinutes: 25,
    mapCount: 14,
    endingCount: 1,
    releaseOrder: 1,
    priorityRank: 2,
    summary: "물결항구 한별 연구소에서 첫 파트너(토리프·숯꼬미·아가핀)를 고르고, 1번 도로 바람언덕·솔바람 마을·반딧불 숲·솔바람 체육관 2단 덩굴 퍼즐·파도 동굴을 거쳐 하늘곶 유적에서 이클립스단 단장 무영과 상성 라이벌 나루에 맞서는 14맵 정통 몬스터 수집 RPG.",
    thumb: "/assets/emerald-monster/astra/title-day.png",
    cast: [
      { id: "actor_hero", name: "하늘", role: "주인공 트레이너", assetId: "oprn-charset-scarloxy-people19" },
      { id: "npc_professor", name: "한별 박사", role: "한별 연구소 박사", assetId: "oprn_emerald_professor" },
      { id: "npc_rival_naru", name: "나루", role: "소꿉친구 라이벌 · 상성 파트너 3연전", assetId: "oprn_emerald_trainer_hero_f_front" },
      { id: "npc_leader_yurim", name: "유림", role: "솔바람 체육관 관장", assetId: "oprn_emerald_trainer_leader_grass" },
      { id: "mx_species_spriglet", name: "토리프", role: "풀 스타터 (토리프→실바리온→벨데로드)", assetId: "harness-monster-leafling-front" },
      { id: "mx_species_coalbit", name: "숯꼬미", role: "불/격투 스타터 (숯꼬미→불박치→마그렉스)", assetId: "harness-monster-sparkit-front" },
      { id: "mx_species_rivulet", name: "아가핀", role: "물 스타터 (아가핀→마린웨이→네레이드)", assetId: "harness-monster-aqualing-front" },
    ],
    beats: EMERALD_CROWN_BEATS,
    styleLock: EMERALD_CROWN_STYLE_LOCK,
  },
  "festival-heart": {
    id: "festival-heart",
    title: "D-7: 축제의 밤에 고백할게!",
    subtitle: "일주일 뒤 불꽃이 터지는 밤 · 현대 청춘 연애 시뮬레이션 RPG",
    genreChoiceId: "story-cutscene",
    targetMinutes: 18,
    mapCount: 16,
    endingCount: 6,
    releaseOrder: 3,
    priorityRank: 3,
    summary: "한빛고 가을 불꽃축제까지 남은 일주일, 전학생 한시우가 축제 기획부에서 한유나·서도현·채소라와 함께 라떼아트·기타 리듬·포스터 검수 미니게임과 선물·D-4 더블부킹 질투 분기를 거쳐 6종 멀티 엔딩에 도달하는 현대 청춘 연애 시뮬레이션 RPG.",
    thumb: "/assets/festival-heart/cg/title-keyart.png",
    cast: [
      { id: "actor_hero", name: "한시우", role: "주인공 · 2학년 3반 전학생", assetId: "oprn-charset-festival-heart" },
      { id: "fh_yuna", name: "한유나", role: "축제 기획부 부장 · 공략 1", assetId: "fh_bust_yuna_base" },
      { id: "fh_dohyun", name: "서도현", role: "밴드부 3학년 기타리스트 · 공략 2", assetId: "fh_bust_dohyun_base" },
      { id: "fh_sora", name: "채소라", role: "미술부 & 편의점 알바 · 공략 3", assetId: "fh_bust_sora_base" },
      { id: "fh_minjae", name: "강민재", role: "2학년 3반 절친 · 연애 윙맨", assetId: "fh_bust_minjae_base" },
    ],
    beats: FESTIVAL_HEART_BEATS,
    styleLock: FESTIVAL_HEART_STYLE_LOCK,
  },
} as const;

export const FLAGSHIP_DEMO_BY_CHOICE: Partial<Record<NewProjectChoiceId, FlagshipDemoId>> = {
  "adventure-jrpg": "chrono-bell",
  "monster-collect": "emerald-crown",
  "partner-raise": "emerald-crown",
  "story-cutscene": "festival-heart",
} as const;

export const FLAGSHIP_DEMO_ID_BY_CHOICE = FLAGSHIP_DEMO_BY_CHOICE;

export function flagshipManifestForChoice(choiceId: NewProjectChoiceId | undefined): FlagshipBeatManifest | undefined {
  const demoId = choiceId ? FLAGSHIP_DEMO_BY_CHOICE[choiceId] : undefined;
  return demoId ? FLAGSHIP_BEAT_MANIFESTS[demoId] : undefined;
}

export const flagshipBeatManifestForChoice = flagshipManifestForChoice;

/**
 * Formats the canonical flagship beat curve & gimmick grammar so the AI assistant can
 * reference the exemplar's pacing, state-mutating world gimmicks, and style lock without copying tiles.
 */
export function formatFlagshipExemplarPrompt(manifest: FlagshipBeatManifest): string {
  const beatLines = manifest.beats.map(
    (b) => `  - [${b.atMinute}분 · ${b.act}] ${b.sceneTitle}: ${b.playerFeel} (도구/기믹: ${b.mechanics.join(", ")})`,
  );
  return [
    `[정본 대표 데모 참고 박자표 · 『${manifest.title}』 (${manifest.targetMinutes}분 · 맵 ${manifest.mapCount}개 · 엔딩 ${manifest.endingCount}종)]`,
    `- 요약: ${manifest.summary}`,
    `- 그림체 잠금: 해상도 ${manifest.styleLock.resolution.width}×${manifest.styleLock.resolution.height} (zoom ${manifest.styleLock.cameraZoom}), 대화창 ${manifest.styleLock.dialogueStyle}, 허용 타일셋 [${manifest.styleLock.allowedTilesetIds.join(", ")}], 외부 저작권 고유명사 금지.`,
    "- 분 단위 상승 곡선과 세계 변화 기믹(박자·기믹 문법만 참고하고 타일은 기획에 맞게 새로 조립):",
    ...beatLines,
  ].join("\n");
}

const FIRST_BUILD_BEATS = 4;
const FINALE_BEAT = /엔딩|결전|최종|스탭롤|크레딧|챔피언 전당/u;

/**
 * 첫 판(MVP, 엔딩 없음)용 박자표 — 앞 박자만 싣는다. 전체 박자표(15맵·엔딩 1종·«챔피언 전당 · 엔딩»)를 같은 지시문의
 * «맵 5장 MVP … 엔딩 없음» 옆에 실으면 두 범위가 부딪힌다(assistant-prompt-review F5).
 */
export function formatFlagshipFirstBuildExemplarPrompt(manifest: FlagshipBeatManifest): string {
  const beats: typeof manifest.beats[number][] = [];
  for (const beat of manifest.beats) {
    if (beats.length >= FIRST_BUILD_BEATS || FINALE_BEAT.test(`${beat.act} ${beat.sceneTitle} ${beat.playerFeel}`)) break;
    beats.push(beat);
  }
  return [
    `[정본 대표 데모 참고 박자표 · 『${manifest.title}』 앞부분 — 첫 판은 이 앞 박자까지만 참고한다. 결전·엔딩 박자는 사용자가 이어서 청할 때 키운다]`,
    `- 그림체 잠금: 해상도 ${manifest.styleLock.resolution.width}×${manifest.styleLock.resolution.height} (zoom ${manifest.styleLock.cameraZoom}), 대화창 ${manifest.styleLock.dialogueStyle}, 허용 타일셋 [${manifest.styleLock.allowedTilesetIds.join(", ")}], 외부 저작권 고유명사 금지.`,
    "- 분 단위 상승 곡선(박자·기믹 문법만 참고하고 타일은 기획에 맞게 새로 조립):",
    ...beats.map((b) => `  - [${b.atMinute}분 · ${b.act}] ${b.sceneTitle}: ${b.playerFeel} (도구/기믹: ${b.mechanics.join(", ")})`),
  ].join("\n");
}

export function formatFlagshipExemplarForPrompt(choiceId: NewProjectChoiceId | undefined): string | undefined {
  const manifest = flagshipManifestForChoice(choiceId);
  return manifest ? formatFlagshipExemplarPrompt(manifest) : undefined;
}

export function validateFlagshipIpCleanliness(serializedText: string): readonly string[] {
  return BANNED_IP_PROPER_NOUNS.filter((noun) => serializedText.includes(noun));
}
