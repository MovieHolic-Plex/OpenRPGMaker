// 조수 v2 — 채팅 한 줄로 시작한 현대·연애 게임에도 장르 기본값을 깐다.
//
// 왜 (2026-10-25 조수 단독 게임 G17/G18): 「현대 한국 배경의 연애 게임」을 빈 프로젝트에서 시작하면 주인공이 판타지 기본 칩(주황 머리 갑옷 영웅)이고,
// 전투가 없는데 체력 하트 HUD 「514/514」가 떴다. 연애 기본값(applyRomanceDefaults: 하루 루프·호감 하트 HUD·장르 잠금으로 주인공 현대 칩·대화창·타이틀)은
// 새 게임 인터뷰에서 연애를 고른 프로젝트에만 깔렸다. 조수가 첫 현대 장소를 지은 뒤 여기서 한 번 깐다.
// 이미 저작자가 정한 값은 덮지 않는다(각 기본값이 ??= 로 동작). 주인공 칩은 손대지 않은 기본(판타지 Actor1 0번)일 때만 바꾼다.
// 2026-12-01 하네스 걷기 §10 6번: 요청 글의 「게임」「연애」「전투」「용사」「소녀」 낱말을 읽지 않는다 — 이 턴의 선언(declare_turn)과 빈 프로젝트 상태만 본다.
//   게임 시작 = 빈 프로젝트의 첫 장소 또는 scope wholeGame · 연애 = genre romance · 전투 = foes·boss·encounters 또는 battle·boss·fieldEnemy 주제 · 검사 주인공 그대로 = genre adventure.
import { applyRomanceDefaults } from "@/project/romancePreset";
import { GENRE_LOCK_PRESETS, refreshGrandfatheredCharsets } from "@/project/genreLock";
import { genreLockCharsetCatalogFilter } from "@/project/genreLockCharsets";
import { fieldMenu, storyFieldMenu } from "@/project/fieldMenu";
import { gameHasCombat } from "@/project/combatPresence";
import { resolveNpcGraphic, withNpcGraphicCatalogFilter } from "@/assets/charsetQuery";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { charsetBattlerForCharacter } from "@/assets/charsetBattlers";
import { sharedFaceIdForCharset } from "@/project/sharedCharacterFaceResolver";
import type { Project } from "@/project/types";
import { declaredTurn, type TurnDeclaration } from "./request/declaration";
const PRISTINE_HERO = new Set([undefined, "easyrpg-charset-actor1", "oprn-charset-heroes1"]);
const isPristineHero = (hero: Project["database"]["actors"][number] | undefined): boolean =>
  !!hero && (
    (PRISTINE_HERO.has(hero.characterResourceId) && (hero.characterIndex ?? 0) === 0)
    // applyStorySetupDefaults 가 genreLock 전에 «젊은 여성»으로 배정한 중세 공주(people3#3)도 현대·연애 셋업 시 교체 대상으로 본다(rom4-08·23·26).
    || (hero.characterResourceId === "easyrpg-charset-people3" && (hero.characterIndex ?? 0) === 3)
  );
const isPristineHeroFace = (faceId: string | undefined): boolean =>
  faceId === undefined
  || faceId === "easyrpg-faceset-actor1-00"
  || faceId === "easyrpg-faceset-people2-03"
  || /^generated-faceset-missing-heroes1-/u.test(faceId);

/** 첫 현대 장소를 지은 뒤 한 번. 깐 것 이름 목록(보고용). */
const gameStart = (turn: TurnDeclaration | undefined, freshStart: boolean): boolean => freshStart || turn?.scope === "wholeGame";
const wantsCombat = (turn: TurnDeclaration | undefined): boolean =>
  !!turn && (turn.foes === true || turn.boss === true || turn.encounters === true || !!turn.topics?.some((t) => t === "battle" || t === "boss" || t === "fieldEnemy"));

export function applyModernSetupDefaults(project: Project, task: string, freshStart = false): string[] {
  const applied: string[] = [];
  const turn = declaredTurn(task);
  const hero = project.database.actors.find((actor) => actor.id === "actor_hero") ?? project.database.actors[0];
  // 연애 기본값이 장르 잠금을 켜며 기본 주인공을 현대 기본 칩(남성)으로 바꾸기 전에 손대지 않은 주인공인지 확인한다.
  const pristineHero = isPristineHero(hero);
  if (gameStart(turn, freshStart) && turn?.genre === "romance" && !project.system.genreLock) {
    // 고정 주인공 이름(한결)·타이틀 부제 자동 주입 배제(2026-12-02) — 기계적 시스템 기본값만 깐다.
    applied.push(...applyRomanceDefaults(project, { force: true, skipCannedCopy: true }).map((name) => `연애 기본값 ${name}`));
  }
  // 주인공 모습을 선언했으면(여자 주인공 등) 그 모습으로 — 연애 잠금·현대 기본 칩(남성)보다 먼저.
  const declaredLook = turn?.hero && pristineHero ? redressStoryHero(project, turn, { allowOverride: true }) : undefined;
  if (declaredLook) {
    if (project.system.genreLock) refreshGrandfatheredCharsets(project);
    applied.push(declaredLook);
  } else if (isPristineHero(hero)) {
    const look = GENRE_LOCK_PRESETS.romance.charsets!.playerDefault;
    hero!.characterResourceId = look.resourceId;
    hero!.characterIndex = look.characterIndex;
    if (isPristineHeroFace(hero!.faceResourceId)) delete hero!.faceResourceId;
    applied.push("주인공 현대 칩");
  }
  applied.push(...applyStorySetupDefaults(project, task, freshStart));
  return applied;
}

/** 이야기 게임의 기본 HUD(체력 끔·시계 켬) — 조수가 HUD 를 고르지 않았는지 알아보는 지문이기도 하다(gameChecks 「HUD 선택」). */
export const STORY_SETUP_HUD = { theme: "minimal", vitals: false, clock: true, tools: false, objective: true, hideEmpty: true } as const;

/**
 * 전투를 말하지 않은 게임(현대든 판타지든): 체력 HUD 를 끈다(연애 기본값이 이미 호감 HUD 를 깔았으면 그대로).
 * 처음엔 현대 장소에만 깔아서 판타지 풍 이야기 게임(장난감 가게 회상)에 하트 다섯 개와 「514/514」가 남았다(2026-10-25 G51).
 * freshStart: 빈 프로젝트에서 처음 장소를 짓는 요청 — 「게임」이라는 낱말이 없어도 게임을 시작하는 것이다(「폐업 직전 장난감 가게 (회상 스토리)」).
 */
export function applyStorySetupDefaults(project: Project, task: string, freshStart = false): string[] {
  const turn = declaredTurn(task);
  if (!gameStart(turn, freshStart)) return [];
  if (wantsCombat(turn)) {
    // 전투 게임은 HUD·메뉴 기본값을 깔지 않지만, 선언한 주인공 모습은 적용한다.
    const look = turn?.hero ? redressStoryHero(project, turn) : undefined;
    return look ? [look] : [];
  }
  const applied: string[] = [];
  if (project.system.fieldHud === undefined) {
    project.system.fieldHud = { ...STORY_SETUP_HUD };
    applied.push("체력 HUD 끔");
  }
  const hero = redressStoryHero(project, turn);
  if (hero) applied.push(hero);
  // 주인공 차림을 바꾸지 않았어도(이미 다른 칩) 공장 기본 무기·방어구는 뺀다 — 전투 없는 게임에 검·방패·갑옷이 남았다(J88).
  if (!gameHasCombat(project) && stripFactoryHeroGear(project)) applied.push("주인공 기본 무기·방어구 뺌");
  // ESC 메뉴도 전투 없는 기본으로 — 스킬·장비·파티가 아무 일도 안 하는 JRPG 틀로 읽혔다(2026-10-25 판정 J39). 저작한 메뉴·연애 메뉴는 그대로.
  if (!fieldMenu(project)) {
    project.meta.oprnFieldMenu = storyFieldMenu();
    applied.push("ESC 메뉴 이야기용");
  }
  return applied;
}

/** 공장 기본 주인공 장비(검·떡갈나무 방패·가죽 갑옷·여행자 모자·집중 부적) — 전투 없는 이야기에서 들고 다닐 까닭이 없다(J43·J88). */
export const FACTORY_HERO_ARMS: Readonly<Record<string, string>> = { weapon: "equip_sword", shield: "equip_oak_shield", armor: "equip_leather_armor", helmet: "equip_traveler_hat", accessory: "equip_focus_charm" };

/** 전투 없는 게임: 주인공 시작 장비 중 공장 기본값만 뺀다(저작자가 고른 장비는 그대로). 뺀 칸 수. */
function stripFactoryHeroGear(project: Project): number {
  const hero = project.database.actors.find((actor) => actor.id === "actor_hero") ?? project.database.actors[0];
  const equipment = hero?.initialEquipment;
  if (!equipment) return 0;
  let n = 0;
  for (const [slot, id] of Object.entries(FACTORY_HERO_ARMS)) if (equipment[slot] === id) { delete equipment[slot]; n++; }
  return n;
}

/**
 * 전투 없는 이야기 게임의 손대지 않은 기본 주인공(판타지 칩 Actor1 0번, 검과 방패를 든 두건 검사)을 평범한 사람 차림으로 갈아입힌다(J43).
 * 그림은 이름표가 아니라 그림 설명으로 찾는다(list_npc_graphics 와 같은 검색) — 선언의 hero(성별·나이)로 고른다: 소녀·젊은 여성·할머니·소년·청년 남성·할아버지. 선언이 없으면 청년 남성(요청 글의 소녀·여자 낱말은 읽지 않는다). 얼굴은 그 칩의 검토된 짝 얼굴, 없으면 비운다(다른 인물의 얼굴을 빌리지 않는다). 저작자가 이미 바꾼 주인공은 그대로.
 */
/** 선언된 주인공 모습 → 칩 검색어(list_npc_graphics 의 그림 설명 낱말). 성별이 없으면 남성, 나이가 없으면 젊은이. */
export function heroQuery(hero: TurnDeclaration["hero"]): string {
  const female = hero?.gender === "female";
  switch (hero?.age) {
    case "child": return female ? "소녀" : "소년";
    case "old": return female ? "할머니" : "할아버지";
    default: return female ? "젊은 여성" : "청년 남성";
  }
}

function redressStoryHero(project: Project, turn: TurnDeclaration | undefined, options: { readonly allowOverride?: boolean } = {}): string | undefined {
  const hero = project.database.actors.find((actor) => actor.id === "actor_hero") ?? project.database.actors[0];
  if (!hero || (!options.allowOverride && !isPristineHero(hero))) return undefined;
  // 모험가·용사가 주인공인 판타지 이야기(전투를 선언하지 않았어도)는 검사 차림이 맞다 — 선언의 genre adventure. 주인공 모습을 선언했으면 그 모습이 먼저다.
  if (turn?.genre === "adventure" && !turn.hero) return undefined;
  const baseQuery = heroQuery(turn?.hero);
  const modernKit = (turn?.kits ?? []).some((k) => /(?:modern_city|modern_campus|jp_city|cyberpunk|sf_station|hunter_gate|occult_zombie)/iu.test(k))
    || Object.values(project.maps ?? {}).some((m) => /(?:modern_city|modern_campus|jp_city|cyberpunk|sf_station|hunter_gate|occult_zombie)/iu.test(m?.tilesetId ?? ""));
  const query = modernKit || project.system.genreLock?.preset === "romance" ? `현대 ${baseQuery}` : baseQuery;
  const filter = genreLockCharsetCatalogFilter(project);
  const pick = (filter ? withNpcGraphicCatalogFilter(filter, () => resolveNpcGraphic(query)) : null)
    ?? resolveNpcGraphic(query)
    ?? (query !== baseQuery ? resolveNpcGraphic(baseQuery) : null);
  const asset = pick ? findCharsetAsset(pick.textureKey) : undefined;
  if (!pick || !asset) return undefined;
  const pristineFace = isPristineHeroFace(hero.faceResourceId);
  hero.characterResourceId = asset.id;
  hero.characterIndex = pick.characterIndex;
  const battler = charsetBattlerForCharacter(asset.id, pick.characterIndex);
  if (battler) hero.battleCharacterResourceId = battler; else delete hero.battleCharacterResourceId;
  if (pristineFace) {
    const face = sharedFaceIdForCharset(pick.textureKey, pick.characterIndex);
    if (face) hero.faceResourceId = face; else delete hero.faceResourceId;
  }
  return `주인공 차림 「${pick.label}」(${pick.appearance ?? query}) — 판타지 검사 기본 칩을 뺐다`;
}
