// 출하 기본값 — 겉모습·소리: 필드 HUD, 전투 곡·전투 배경, 파티 칩·이름, 창 모양. 차례는 shipDefaults.ts 의 applyShipDefaults.
import { listAudioResources } from "@/assets/audioResourceCatalog";
import { OPRN_BGM_ASSETS } from "@/assets/oprnBgmAssets";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { findNpcGraphicMatches, queryNpcGraphics } from "@/assets/charsetQuery";
import { climateBattleBackground, dungeonBattleBackground, isForestNamedMap, placeNameBattleBackground } from "@/battle/battleBackdrop";
import { DEFAULT_BATTLE_FIELD_BACKGROUND_ID, FIELD_BATTLE_BACKGROUND_ID } from "@/project/databaseEnemyTroopRecordModel";
import { createBlankProject } from "@/project/defaults";
import { blueprintPremiseText } from "@/project/blueprintAssembly";
import { sharedFaceForCharset } from "@/project/sharedCharacterFaceResolver";
import { appearancePrimaryPortrait, findAppearanceForCharset } from "@/project/characterAppearances";
import { normalizeActorRecord, totalExpForLevel } from "@/project/actorModel";
import { normalizeClassRecord } from "@/project/databaseRecordModel";
import { charsetBattlerForCharacter } from "@/assets/charsetBattlers";
import { bustOfChip } from "./speakerBust";
import type { Project } from "@/project/types";
import { applyThemeBackdrop } from "../place/placeTheme";
import { asPresetHud, HUD_SOURCES, normalizeFieldHud, projectCanLoseHp, projectFieldHpChanges, projectHudUse, resolvedHudWidgets, unusedHudGauges } from "@/project/fieldHud";
import { hudIsStoryTemplate } from "../judge/hudTitleChecks";
import { battleSites } from "../judge/combatChecks";
import { fillRegionBattleBgm, stableHash } from "./shipBattleMusic";
import { applyUiLook, pickUiLook, uiLookFacts } from "@/project/uiLook";
import type { GameBlueprintHudChoice } from "@/project/gameBlueprint";

export type Obj = Record<string, unknown>;

let factoryCache: Project | undefined;

const factory = (): Project => (factoryCache ??= createBlankProject() as Project);

/** 청사진에서 모델이 고른 HUD 선택(blueprint.hud)을 프로젝트에 입힌다. */
export function applyBlueprintHud(project: Project, choice: GameBlueprintHudChoice): string[] {
  if (choice === "off") {
    project.system.fieldHud = { theme: "chase", vitals: false, clock: false, tools: false, objective: true, hideEmpty: true, widgets: [] };
    return ["필드 HUD → off(청사진 선택 — 목표 줄만)"];
  }
  const next = normalizeFieldHud({ theme: choice, objective: true });
  delete next.widgets;
  project.system.fieldHud = next;
  return [`필드 HUD → ${choice}(청사진 선택)`];
}

/**
 * 필드 HUD 를 아무도 고르지 않았다(편집기 기본 — 하트 체력·숫자). 무엇을 띄울지는 청사진 선택(blueprint.hud)과 이 게임의 사실로 정한다:
 *  - 청사진에 hud 가 적혀 있으면 그것을 따른다(이후 reconcileFieldHud 가 쓰지 않는 몸 게이지만 걸러낸다).
 *  - 필드에서 체력이 깎이는 게임: 실시간 액션 = adventure(체력·마력·도구·스태미나), 고딕/공포 = horror(꽃잎 생명), 턴제 다인 = party, 그 밖 = hearts.
 *  - 필드에서 체력이 안 깎이는 게임:
 *      · 몬스터 수집 = collector(지역 이름 + 목표 줄)
 *      · 시간 + 생활 에너지 = farm(시계·소지금·기력·도구)
 *      · 시간 시스템 켜짐 = minimal(체력 끔·시계 켬 + 목표 줄)
 *      · 청사진이 있고 맵이 둘 이상인 탐험/RPG(공포·연애 제외) = collector(현재 지역 이름 + 목표 줄)
 *      · 그 밖(단일 맵·전투/시간 없는 이야기·공포) = chase(목표 줄만)
 * 글꼴·판(껍질)은 여기서 정하지 않는다 — fillUiLook 이 게임의 모습 한 벌로 정한다.
 */
export function fillFieldHud(project: Project): string[] {
  if (project.gameBlueprint?.hud) return applyBlueprintHud(project, project.gameBlueprint.hud);
  const facts = uiLookFacts(project);
  const darkHorror = facts.era === "gothic" || (facts.tones ?? []).some((t) => t === "horror" || t === "gothic");
  if (!projectFieldHpChanges(project)) {
    if (project.system.battleUiStyle === "pokemon" || facts.era === "monster") {
      const next = normalizeFieldHud({ theme: "collector", objective: true });
      delete next.widgets;
      project.system.fieldHud = next;
      return ["필드 HUD → collector(몬스터 수집 — 지역명·목표 줄)"];
    }
    if (project.system.timeSystem?.enabled === true) {
      if (project.system.energy) {
        const next = normalizeFieldHud({ theme: "farm", objective: true });
        delete next.widgets;
        project.system.fieldHud = next;
        return ["필드 HUD → farm(시간·생활 에너지)"];
      }
      project.system.fieldHud = { theme: "minimal", vitals: false, clock: true, tools: false, objective: true, hideEmpty: true };
      return ["필드 HUD → minimal(시간 시스템 — 시계·목표 줄)"];
    }
    const namedMaps = Object.values(project.maps).filter((m) => !!m.name?.trim()).length;
    const isRomance = project.system.genreLock?.preset === "romance";
    if (project.gameBlueprint && namedMaps >= 2 && !darkHorror && !isRomance) {
      const next = normalizeFieldHud({ theme: "collector", objective: true });
      delete next.widgets;
      project.system.fieldHud = next;
      return ["필드 HUD → collector(다중 지역 탐험 — 지역명·목표 줄)"];
    }
    project.system.fieldHud = { theme: "chase", vitals: false, clock: false, tools: false, objective: true, hideEmpty: true, widgets: [] };
    return [projectCanLoseHp(project) ? "필드 HUD 끔(체력은 전투 안에서만 바뀐다 — 목표 줄만)" : "필드 HUD 끔(체력이 줄 일이 없다 — 목표 줄만)"];
  }
  const action = project.system.actionCombat?.enabled === true;
  const theme = action ? "adventure" : darkHorror ? "horror" : (project.system.startActorIds?.length ?? 0) > 1 ? "party" : "hearts";
  // 목표 줄은 둔다(기본 HUD 에서도 보이던 줄) — normalizeFieldHud 는 빠진 objective 를 끈다.
  const next = normalizeFieldHud({ theme, objective: true });
  delete next.widgets;
  project.system.fieldHud = next;
  return [`필드 HUD → ${theme}`];
}

/**
 * 필드 HUD 를 이 게임이 실제로 쓰는 것에 맞춘다 — 끝맺음마다 돈다(같은 게임에 두 번 돌아도 같은 결과).
 *  - 아무도 안 골랐거나 이야기 기본 템플릿 그대로면 fillFieldHud 가 고른다. 전에는 «HUD 선택» 관문이 모델에게 고르라고 시켰는데, 모델은 테마가 무엇을
 *    띄우는지 모른 채 이름으로 골랐다(2026-11-11 Terra 두 판 모두 adventure = 체력·마력 막대 + 도구 5칸 + 스태미나, 실시간 액션용).
 *  - 고른 테마가 띄우는 몸 게이지 가운데 이 게임이 쓰지 않는 것(체력이 줄 일이 없는데 체력, 마력 드는 기술이 없는데 마력, 액션 전투가 아닌데 스태미나)은 뺀다.
 *    그 판은 체력만 꺼서 「마력 43/43」 막대 하나가 모래 위에 혼자 떠 있었다.
 *  - 저자가 직접 짠 widgets(꽃잎 생명·호감 게이지)는 건드리지 않는다. 전에 뺀 게이지는 전투·기술이 생기면 돌아온다(asPresetHud).
 */
export function reconcileFieldHud(project: Project): string[] {
  if (project.system.fieldHud === undefined || hudIsStoryTemplate(project)) return fillFieldHud(project);
  const hud = asPresetHud(project.system.fieldHud);
  if (hud.widgets !== undefined) {
    // vitals=false 인데 기본 체력 하트(id="health", source="hp")가 남아 연애·이야기 HUD에 누출된 경우 정리한다(rom3-09).
    if (hud.vitals === false && hud.widgets.some((w) => w.id === "health" && w.source === "hp")) {
      project.system.fieldHud = { ...hud, widgets: hud.widgets.filter((w) => !(w.id === "health" && w.source === "hp")) };
      return ["필드 HUD vitals=false 설정에 맞춰 기본 체력 하트(health) 위젯을 제거했다"];
    }
    return [];
  }
  // adventure 는 실시간 액션 전투의 HUD 다(체력·마력 막대 + 도구 5칸 + 스태미나 — 화면 왼쪽 위 3분의 1). 턴제 게임에 고른 것은 이름으로 고른 것이라
  // 함수가 고르는 값으로 바꾼다. 몸 게이지를 끄기로 한 것은 지킨다.
  if (hud.theme === "adventure" && project.system.actionCombat?.enabled !== true) {
    const notes = fillFieldHud(project);
    if (!hud.vitals && project.system.fieldHud) project.system.fieldHud = { ...project.system.fieldHud, vitals: false };
    return [`필드 HUD adventure(실시간 액션용)는 턴제 게임에 맞지 않아 바꿨다 — ${notes.join(" ")}`];
  }
  const shown = (config: typeof hud) => resolvedHudWidgets(config).map((w) => w.id).join(",");
  const unused = unusedHudGauges(hud, projectHudUse(project));
  const drop = new Set(unused.map((w) => w.id));
  const next = unused.length ? { ...hud, widgets: resolvedHudWidgets(hud).filter((w) => !drop.has(w.id)) } : hud;
  if (shown(next) === shown(project.system.fieldHud)) return [];
  project.system.fieldHud = next;
  return unused.length ? [`필드 HUD(${hud.theme})에서 이 게임의 필드에서 바뀌지 않는 칸을 뺐다: ${unused.map((w) => w.label || (w.kind === "party" ? "동료 판" : HUD_SOURCES[w.source])).join(", ")}`] : [`필드 HUD(${hud.theme})에 전에 뺀 칸을 되돌렸다(이제 필드에서 바뀐다)`];
}

// ── 전투 곡 ─────────────────────────────────────────────────────────────

const OPRN_BATTLE_IDS: ReadonlySet<string> = new Set(OPRN_BGM_ASSETS.filter((a) => a.scenes.includes("battle")).map((a) => a.id));

/** 이야기 글 — 청사진이 있으면 그것, 없으면(v1) 제목 + 요청 글. */
export const premiseOf = (project: Project, story: string): string => project.gameBlueprint ? blueprintPremiseText(project, project.gameBlueprint) : `${project.meta.title ?? ""} ${story}`.trim();

export function fillBattleBgm(project: Project, story: string): string[] {
  const fallback = String((factory().system as unknown as Obj).battleBgmResourceId ?? "");
  const premise = premiseOf(project, story);
  const all = listAudioResources("music", project).filter((r) => r.id !== fallback);
  const oprnBattle = all.filter((r) => OPRN_BATTLE_IDS.has(r.id));
  const pool = oprnBattle.length ? oprnBattle : all.filter((r) => r.tags.includes("battle") || r.tags.includes("전투"));
  const pick = pool[stableHash(premise) % Math.max(1, pool.length)];
  if (!pick) return [];
  project.system.battleBgmResourceId = pick.id;
  return [`전투 곡 ${fallback} → ${pick.id}(${pick.name})`, ...fillRegionBattleBgm(project)];
}

// ── 전투 배경 ───────────────────────────────────────────────────────────

/** 청사진 단계 순서로 이 맵 바로 앞 단계의 장소 맵들(장소는 맵 id 또는 맵 이름). */
function blueprintPredecessors(project: Project, mapId: string): string[] {
  const steps = project.gameBlueprint?.steps ?? [];
  const map = project.maps[mapId];
  const matches = (place: string) => Object.values(project.maps).filter((m) => m.id === place || (!!m.name?.trim() && m.name.trim() === place.trim())).map((m) => m.id);
  const out: string[] = [];
  for (let i = 1; i < steps.length; i += 1) {
    const here = steps[i]!.place;
    if (here !== mapId && map?.name?.trim() !== here.trim()) continue;
    for (const id of matches(steps[i - 1]!.place)) if (id !== mapId) out.push(id);
  }
  return out;
}

/** 들어오는 길을 거꾸로 따라(가까운 것부터) 처음 만나는 던전·동굴 맵의 배경. 없으면 undefined. */
function nearestDungeonAncestor(project: Project, mapId: string): string | undefined {
  const seen = new Set([mapId]);
  let frontier = [mapId];
  while (frontier.length) {
    const next: string[] = [];
    for (const id of frontier) for (const from of [...entranceSources(project, id), ...blueprintPredecessors(project, id)].sort()) {
      if (seen.has(from)) continue;
      seen.add(from);
      const own = project.maps[from]?.battleBackground;
      if (own === "battle-scenery-cave") return own;
      const dungeon = dungeonBattleBackground(project, from);
      if (dungeon) return dungeon;
      next.push(from);
    }
    frontier = next;
  }
  return undefined;
}

/**
 * 이 맵과 같은 종류라고 말할 수 있는 겹 배경 — 눈 기후, 던전·동굴(이름·칩셋), 숲·사막 이름, 버들항 들판 칩셋의 마을·들(평원).
 * 그 밖(실내 칩셋·도시 이름·모르는 칩셋)은 undefined — 다른 지형 그림을 짐작으로 깔지 않는다.
 */
function sameKindBackground(project: Project, mapId: string): string | undefined {
  const sure = climateBattleBackground(project, mapId) ?? dungeonBattleBackground(project, mapId);
  if (sure) return sure;
  if (isForestNamedMap(project, mapId)) return DEFAULT_BATTLE_FIELD_BACKGROUND_ID;
  const named = placeNameBattleBackground(project, mapId);
  if (named === "battle-scenery-desert") return named;
  return project.maps[mapId]?.tilesetId === "beodeul_city" ? "battle-scenery-plains" : undefined;
}

/** 이 맵으로 들어오는 이동 명령(transfer)이 있는 다른 맵들 — 맵 id 순서. */
function entranceSources(project: Project, mapId: string): string[] {
  const out = new Set<string>();
  const visit = (node: unknown, from: string, depth = 0): void => {
    if (depth > 24 || !node || typeof node !== "object") return;
    if (Array.isArray(node)) { for (const item of node) visit(item, from, depth + 1); return; }
    const o = node as Obj;
    if (o.kind === "transfer" && o.mapId === mapId && from !== mapId) out.add(from);
    for (const value of Object.values(o)) if (value && typeof value === "object") visit(value, from, depth + 1);
  };
  for (const map of Object.values(project.maps).sort((a, b) => a.id.localeCompare(b.id))) visit(map.events ?? [], map.id);
  return [...out];
}

/**
 * 전투가 나는데 배경을 안 정한 맵에 그 장소의 배경을 맵 값으로 적는다. 차례: 세계·종류 표(place/placeTheme) → 같은 종류라고 말할 수 있는 겹 배경
 * (sameKindBackground) → 들어오는 길을 거꾸로 따라 가장 가까운 던전·동굴 조상(「마왕의 방」은 「마왕의 동굴」 안쪽이다) → «그 맵 그대로»(필드 화면).
 * 짐작으로 다른 지형 그림(실내 = 동굴, 도시 = 풀밭, 모르면 숲)을 깔지 않는다. 지형 태그 배경은 런타임에서 맵 값보다 앞서므로 그대로 이긴다.
 */
export function fillBattleBackgrounds(project: Project, evidence: string): string[] {
  const out: string[] = [];
  for (const mapId of [...new Set(evidence.split(",").map((s) => s.trim()).filter(Boolean))]) {
    const map = project.maps[mapId];
    if (!map || (map.battleBackground && map.battleBackground !== FIELD_BATTLE_BACKGROUND_ID)) continue;
    // 세계 장소는 그 장소의 테마가 먼저다 — 이름 낱말로는 「잠든 태양의 피라미드」 가 사막인지 모른다(숲 배경이 됐다).
    const themed = applyThemeBackdrop(project, mapId);
    if (themed.note) { out.push(themed.note); continue; }
    if (map.battleBackground === FIELD_BATTLE_BACKGROUND_ID) continue;
    const id = sameKindBackground(project, mapId) ?? nearestDungeonAncestor(project, mapId) ?? FIELD_BATTLE_BACKGROUND_ID;
    map.battleBackground = id;
    out.push(`전투 배경 ${map.name || mapId} → ${id}`);
  }
  return out;
}

/**
 * 도트 측면 전투가 있는 게임은 적 발밑에 이름표와 체력 막대를 띄운다(『폴른 스타』와 같은 기본 — battleLook.enemyNames·enemyHp).
 * 도트 측면 스킨은 원작처럼 적 체력을 숨기는 것이 기본이라, 얼마나 남았는지 모른 채 «공격» 만 누르게 됐다. 저작자가 이미 고른 칸은 그대로 둔다.
 */
export function fillEnemyHpLook(project: Project): string[] {
  const monsters = project.system.battleParty === "monsters" || project.system.monsterBattleParty === true || project.system.battleUiStyle === "pokemon";
  if (monsters || !battleSites(project).length) return [];
  const look = { ...(project.system.battleLook ?? {}) };
  if (look.enemyHp !== undefined && look.enemyNames !== undefined) return [];
  if (look.enemyHp === undefined) look.enemyHp = true;
  if (look.enemyNames === undefined) look.enemyNames = true;
  project.system.battleLook = look;
  return ["전투 화면 — 적 이름표·체력 막대 켬"];
}

// ── 파티 모습·얼굴 ───────────────────────────────────────────────────────

const DEFAULT_QUERIES = ["청년", "젊은 여성", "청년 남성", "파란 머리 청년", "금발 머리 청년", "소녀"] as const;
const GENERIC_CHIP_TOKENS: ReadonlySet<string> = new Set(["여성", "남성", "여자", "남자", "소녀", "소년", "청년", "노인", "아이"]);

export interface ChipPick { readonly resourceId: string; readonly index: number; readonly label: string; readonly face?: string; readonly appearanceId?: string }

export function pickChip(
  text: string,
  avoid: ReadonlySet<string>,
  overrides: Project["charsetLabels"],
  project?: Pick<Project, "assets" | "database"> & Partial<Pick<Project, "maps">>,
  actorText?: string,
): ChipPick | undefined {
  const hasUploaded = Boolean(
    overrides?.some((o) => o.spriteType === "uploaded")
    || Object.values(project?.assets?.uploaded ?? {}).some((a) => a.kind === "charset"),
  );
  const trimmed = (text ?? "").trim();
  const rawTokens = trimmed
    ? trimmed.split(" ").map((w) => w.trim()).filter((w) => w.length >= 2)
    : [];
  const specificTokens = rawTokens.filter((w) => !GENERIC_CHIP_TOKENS.has(w));
  const genericTokens = rawTokens.filter((w) => GENERIC_CHIP_TOKENS.has(w));
  const mapTilesets = Object.values(project?.maps ?? {}).map((m) => String(m?.tilesetId ?? ""));
  const hasModernTileset = mapTilesets.some((id) => /(?:modern_city|modern_campus|jp_city|sf_station|cyberpunk|hunter_gate|occult_zombie)/iu.test(id));
  const hasSteampunkTileset = mapTilesets.some((id) => /steampunk/iu.test(id));
  const hasHistoricalOrFantasyTileset = !hasModernTileset && mapTilesets.some((id) =>
    /(?:pirate_isles|beodeul|wild_frontier|snow_north|desert_east|sky_island|prehistoric|wizarding_world|gothic_manor|joseon_baram|murim_wuxia|sengoku_edo|steampunk_city)/iu.test(id),
  );
  const explicitModern = /(현대|도시|서울|강남|밤거리|상점가|번화가|편의점|24시|지하철|전철역|심야버스|버스|아파트|사무실|병원|스마트폰|사이버|해커|뒷골목|우주|기지|(?<![A-Za-z])SF(?![A-Za-z])|상담|심리|벙커|통제실|수경재배|빙하기|연구실|연구소|실험실|법정|변호사|재판|탐정|동아리|밴드|강당|포차|라멘|폐가|유튜버|생방송|좀비|아포칼립스|헌터|게이트|캠퍼스|대학교|고등학교|교복)/iu.test(text);
  const fantasyPremise = /(마법학교|마법학원|마법사|판타지|용사|기사|마왕|슬라임|던전|엘프|드래곤|길드|모험가|해적|해적선|항해|선장|갑판|범선|보물섬|선원|대항해|pirate|galleon|ship|captain|중세|왕국|신전|사막|설원|선사|하늘섬|고딕|바이킹|스팀펑크)/iu.test(text);
  const modernPremise = !hasHistoricalOrFantasyTileset && (hasModernTileset || explicitModern || (!fantasyPremise && /(학교|교실|옥상|연애|카페|북카페|서점|미술관|전시실|공포|호러)/iu.test(text)));
  const joseonPremise = !hasModernTileset && /(조선|무림|객잔|저잣거리|주막|협객|한복|선비|무협)/iu.test(text);
  const steampunkPremise = hasSteampunkTileset || /(스팀펑크|증기|시계탑|태엽|빅토리아|오토마톤|steampunk|clockwork|victorian)/iu.test(text);
  const nonHumanHero = /(고양이로\s*변한|고양이\s*탐정|고양이\s*주인공|슬라임이\s*된|슬라임이\s*되어|언데드\s*주인공|좀비\s*주인공|해골\s*주인공|몬스터\s*주인공|괴물\s*주인공)/iu.test(text);
  const FEMALE_RE = /(왕녀|공주|여왕|소녀|아가씨|여고생|여주|여성|여자|히로인|성녀|무녀|아리아|설아|수아|서연|유나|하윤|채린|은채|유진|민서|다은|채원|서현|수빈|연화|클라라|클레어|노바|엘레나|리나|princess|girl|woman|female)/iu;
  const MALE_RE = /(왕자|소년|남고생|남학생|청년|남성|남자|레오|하준|도윤|재민|시우|지훈|민준|태현|도현|유찬|서준|현우|루카스|카시안|아더|이안|이현|진무|카이|마르코|하루토|민재|태오|렌|prince|boy|man|male)/iu;
  // 배우 본인 이름·직업(actorText)에서 성별을 먼저 판정한다 — 전체 premise 안의 동료 이름(클라라·엘레나) 때문에
  // 남성 주인공(마르코·카시안)이 공주 칩(people3#3)으로 배정되던 JRPG R1 결함 방지.
  const own = (actorText ?? "").trim();
  const ownFemale = own ? FEMALE_RE.test(own) : false;
  const ownMale = own ? (!ownFemale && MALE_RE.test(own)) : false;
  const wantFemale = ownFemale || (!ownMale && FEMALE_RE.test(text));
  const wantMale = ownMale || (!wantFemale && MALE_RE.test(text));
  const piratePremise = /(해적|선장|항해|갑판|선원|범선|pirate|captain)/iu.test(text);
  const eraQueries = modernPremise
    ? (wantFemale ? ["현대 소녀", "현대 여성", "현대 학생", "citizens", "modern"] : ["현대 학생", "현대 청년", "현대 여성", "회사원", "시민", "modern"])
    : joseonPremise
      ? (wantFemale ? ["여협", "무협 여성", "한복 여성", "무희", "협녀", "조선", "여성"] : ["무협", "조선", "선비", "무사", "협객", "상인"])
      : wantFemale
        ? ["공주", "왕녀", "소녀", "젊은 여성", "마법사"]
        : wantMale
          ? (piratePremise ? ["해적", "선장", "선원", "모험가", "검사", "청년 남성"] : ["기사", "검사", "모험가", "청년 남성", "용사"])
          : [];
  const textQueries = trimmed ? [...new Set([...eraQueries, trimmed, ...specificTokens, ...genericTokens])] : [...eraQueries];
  const tryQueries = (queries: readonly string[], allowUploadedFallback: boolean, allowFacelessEra = false): ChipPick | undefined => {
    for (const query of queries) {
      const matches = queryNpcGraphics(query, 20, overrides);
      const uploadedPicks: (ChipPick | undefined)[] = [undefined, undefined];
      const bundledPicks: (ChipPick | undefined)[] = [undefined, undefined];
      for (const match of matches) {
        const entry = match.entry;
        const tkLow = entry.textureKey.toLowerCase();
        if (tkLow.startsWith("tex_oprn_charset_actor_poses")) continue;
        // 성별 불일치 방지(예: 왕녀 아리아가 백발 노장군, 소년 용사 레오가 주황머리 여성으로 뽑히던 R12 회귀 방지).
        if (wantFemale && entry.gender === "male") continue;
        if (wantMale && entry.gender === "female") continue;
        // 현대/도시/학교/사이버/호러 게임에서는 modern 칩셋을 허용해 중세 갑옷 기사(heroes1)가 남지 않게 한다.
        const isModernSheet = tkLow.startsWith("tex_oprn_charset_modern");
        if (isModernSheet && !modernPremise) continue;
        if (
          tkLow.startsWith("tex_oprn_charset_scarloxy_people")
          || tkLow.startsWith("tex_scarloxy_charset_people")
          || tkLow.startsWith("tex_oprn_charset_wizarding")
        ) continue;
        // 인간 주인공 게임에서 언데드/몬스터/동물/슬라임 시트가 주인공으로 뽑히지 않게 막는다(r5-02 좀비 용사 회귀 방지).
        if (!nonHumanHero && /(?:undead|monster|animal|slime|demon|goblin|skeleton|zombie|dragon)/u.test(tkLow)) continue;
        // 현대/SF/조선/스팀펑크 게임에서 판타지 중세 갑옷 기사(heroes1) 또는 밝은 애니 판타지(fantasy_realms) 폴백을 피한다(JRPG R6 05 클레어 P1).
        if ((modernPremise || joseonPremise || steampunkPremise) && (tkLow.includes("heroes1") || tkLow.includes("fantasy_realms"))) continue;
        const asset = findCharsetAsset(entry.textureKey);
        const isUploaded = !asset && (entry.spriteType === "uploaded" || project?.assets?.uploaded?.[entry.textureKey]?.kind === "charset");
        if (!asset && !isUploaded) continue;
        if (!allowUploadedFallback && match.score <= 0) continue;
        const resourceId = asset ? asset.id : entry.textureKey;
        const key = `${resourceId}#${entry.characterIndex}`;
        if (avoid.has(key)) continue;
        const appearance = findAppearanceForCharset(project, resourceId, entry.characterIndex);
        const face = appearancePrimaryPortrait(appearance, "face")?.resourceId
          ?? sharedFaceForCharset(entry.textureKey, entry.characterIndex)?.resourceId;
        if (!face && !isUploaded && !(allowFacelessEra && (isModernSheet || joseonPremise))) continue;
        const slot = bustOfChip(resourceId, entry.characterIndex, project) ? 0 : 1;
        const pick: ChipPick = {
          resourceId,
          index: entry.characterIndex,
          label: entry.label,
          ...(face ? { face } : {}),
          ...(appearance ? { appearanceId: appearance.id } : {}),
        };
        if (isUploaded) {
          uploadedPicks[slot] ??= pick;
          if (slot === 0) return uploadedPicks[0];
        } else {
          bundledPicks[slot] ??= pick;
          if (!hasUploaded && slot === 0) return bundledPicks[0];
        }
      }
      const winner = uploadedPicks[0] ?? uploadedPicks[1] ?? bundledPicks[0] ?? bundledPicks[1];
      if (winner) return winner;
    }
    return undefined;
  };
  if (textQueries.length) {
    if (modernPremise) {
      const modernEraPick = tryQueries(eraQueries, false, true);
      if (modernEraPick) return modernEraPick;
    }
    const direct = tryQueries(textQueries, false, false);
    if (direct) return direct;
    if (modernPremise || joseonPremise) {
      const eraPick = tryQueries(eraQueries, false, true);
      if (eraPick) return eraPick;
    }
  }
  return tryQueries(DEFAULT_QUERIES, true, modernPremise || joseonPremise);
}

/**
 * 시작 파티 중 편집기 기본 칩·기본 얼굴이 남은 인물: 이름·청사진 이야기(장르·제목·목표·요청)로 공용 칩을 고르고 그 칩의 검토된 짝 얼굴을 준다.
 * 모델이 고른 칩은 두고 얼굴만 기본이면 그 칩의 짝 얼굴, 짝이 없으면 얼굴을 비운다(다른 인물 얼굴을 붙이지 않는다).
 */
export function fillPartyLooks(project: Project, story: string): string[] {
  const f = factory();
  const fActors = new Map(f.database.actors.map((a) => [a.id, a]));
  const party = (project.system.startActorIds ?? []).map((id) => project.database.actors.find((a) => a.id === id)).filter((a): a is NonNullable<typeof a> => !!a);
  const premise = premiseOf(project, story);
  const used = new Set<string>([...f.database.actors.filter((a) => (project.system.startActorIds ?? []).includes(a.id)).map((a) => `${a.characterResourceId}#${a.characterIndex ?? 0}`),
    ...party.map((a) => `${a.characterResourceId}#${a.characterIndex ?? 0}`)]);
  // 맵에 선 사람의 칩도 피한다 — 주인공이 마을 사람과 같은 얼굴로 서지 않게(사람을 놓을 때는 주인공 칩을 피하지만 주인공은 그 뒤에 정해진다).
  // 시트만 다른 같은 모습의 사람은 여기서 피하지 않는다(흉상·전투 그림이 다 있는 주인공 칩이 몇 없다) — 주인공이 정해진 뒤 그 사람을 다시 입힌다(story/heroTwins).
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) for (const page of ev.pages ?? []) {
    const g = page.graphic as { sprite?: { id?: string }; pattern?: number } | undefined;
    const spriteId = g?.sprite?.id;
    const resId = spriteId ? (findCharsetAsset(spriteId)?.id ?? (project.assets.uploaded[spriteId]?.kind === "charset" ? spriteId : undefined)) : undefined;
    if (resId && typeof g?.pattern === "number") used.add(`${resId}#${decodeCharsetFrameIndex(g.pattern).characterIndex}`);
  }
  const out: string[] = [];
  const MALE_HERO_RE = /(?:왕자|소년|남고생|남학생|청년|남성|남자|레오|하준|도윤|재민|시우|지훈|민준|태현|도현|유찬|서준|현우|루카스|카시안|아더|이안|이현|진무|카이|마르코|하루토|민재|태오|렌|기사|검사|선장|\b(?:prince|boy|man|male)\b)/iu;
  const FEMALE_ACTOR_RE = /(?:여성|여자|소녀|공주|여왕|아가씨|여전사|무녀|성녀|\b(?:female|woman|girl|princess|queen|lady)\b)/iu;
  for (const actor of party) {
    const fa = fActors.get(actor.id);
    const nickname = actor.nickname && actor.nickname !== "없음" ? actor.nickname : "";
    const clsName = project.database.classes.find((c) => c.id === actor.classId)?.name ?? "";
    const linkedAppDesc = actor.appearanceId
      ? (project.database.characterAppearances ?? []).find((a) => a.id === actor.appearanceId)?.description ?? ""
      : "";
    const actorOwn = `${actor.name} ${nickname} ${clsName} ${linkedAppDesc}`.trim();
    const isStalePrincessOnMale = actor.characterResourceId === "easyrpg-charset-people3"
      && (actor.characterIndex ?? 0) === 3
      && MALE_HERO_RE.test(actorOwn)
      && !FEMALE_ACTOR_RE.test(actorOwn);
    if (!fa && !isStalePrincessOnMale) continue;
    const lookDefault = (!!fa && fa.characterResourceId === actor.characterResourceId && (fa.characterIndex ?? 0) === (actor.characterIndex ?? 0))
      || isStalePrincessOnMale;
    const faceDefault = (!!fa && !!actor.faceResourceId && fa.faceResourceId === actor.faceResourceId)
      || (isStalePrincessOnMale && actor.faceResourceId === "easyrpg-faceset-people2-03");
    if (lookDefault) {
      const pick = pickChip(`${actorOwn} ${premise}`, used, project.charsetLabels, project, actorOwn);
      if (pick) {
        actor.characterResourceId = pick.resourceId;
        actor.characterIndex = pick.index;
        const existingApp = actor.appearanceId
          ? (project.database.characterAppearances ?? []).find((a) => a.id === actor.appearanceId)
          : undefined;
        const existingCustomPortrait = existingApp?.face?.resourceId ?? existingApp?.bust?.resourceId;
        const existingCustomUploaded = Boolean(existingCustomPortrait && project.assets?.uploaded?.[existingCustomPortrait]);
        if (!existingCustomUploaded && pick.appearanceId) actor.appearanceId = pick.appearanceId;
        // 전투에 서는 그림도 그 칩의 것으로 — 없는 칩이면 비워 런타임 기본에 맡긴다(다른 사람의 전투 그림을 남기지 않는다).
        const battler = charsetBattlerForCharacter(pick.resourceId, pick.index);
        if (battler) actor.battleCharacterResourceId = battler; else delete (actor as { battleCharacterResourceId?: string }).battleCharacterResourceId;
        used.add(`${pick.resourceId}#${pick.index}`);
        const faceNote = existingCustomUploaded
          ? (actor.faceResourceId = existingCustomPortrait, ` + 전용 초상 ${existingCustomPortrait}`)
          : (faceDefault || !actor.faceResourceId
            ? (pick.face ? (actor.faceResourceId = pick.face, ` + 짝 얼굴 ${pick.face}`) : (delete (actor as { faceResourceId?: string }).faceResourceId, ""))
            : "");
        out.push(`${actor.name} 모습 → ${pick.label}(${pick.resourceId}#${pick.index})${faceNote}`);
        continue;
      }
    }
    if (faceDefault) {
      const pairedAppearance = findAppearanceForCharset(project, actor.characterResourceId, actor.characterIndex ?? 0);
      const paired = appearancePrimaryPortrait(pairedAppearance, "face")?.resourceId
        ?? sharedFaceForCharset(actor.characterResourceId ?? "", actor.characterIndex ?? 0)?.resourceId;
      if (paired && paired !== fa?.faceResourceId) {
        actor.faceResourceId = paired;
        if (pairedAppearance) actor.appearanceId = pairedAppearance.id;
        out.push(`${actor.name} 얼굴 → 지금 칩의 짝 얼굴 ${paired}`);
      }
      else if (!lookDefault) { delete (actor as { faceResourceId?: string }).faceResourceId; out.push(`${actor.name} 얼굴 비움(지금 칩에 검토된 짝 얼굴이 없다)`); }
    }
  }
  return out;
}

// ── 파티 이름 · 창 모양 · 게임 오버 · 입구 그림 ──────────────────────────────

const MALE_NAMES = ["도윤", "하람", "이안", "시온", "태오", "라온"] as const;

const FEMALE_NAMES = ["서린", "유하", "아린", "하은", "소이", "나래"] as const;

const hashText = (text: string): number => { let h = 2166136261; for (let i = 0; i < text.length; i += 1) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };

/**
 * 시작 파티 중 편집기 기본 이름(「주인공」)이 남은 인물에 이름을 준다 — 칩 이름표·이야기 낱말이 여성을 말하면 여성 이름, 아니면 남성 이름에서
 * 청사진 제목+인물 id 해시로 하나. 프로젝트의 다른 인물·이벤트·청사진 인물 이름에 든 이름은 건너뛴다 — 같은 이름뿐 아니라 그 이름을 품은 것도
 * (2026-11-12 Haiku r1h-mystery: 용의자 「이도윤 (조카)」가 있는 게임의 주인공이 「도윤」이 되어 엔딩이 «도윤은 … 이 여정을 끝까지 걸어냈다» 로 맺었다).
 */
export function fillPartyNames(project: Project, _story: string): string[] {
  const f = factory();
  const fActors = new Map(f.database.actors.map((a) => [a.id, a]));
  const taken = new Set<string>([...project.database.actors.map((a) => a.name.trim()), ...Object.values(project.maps).flatMap((m) => (m.events ?? []).map((e) => String(e.name ?? "").trim())),
    ...(project.gameBlueprint?.steps ?? []).flatMap((s) => [s.who ?? "", s.event])].filter(Boolean));
  const used = (name: string) => [...taken].some((other) => other.includes(name));
  const seed = project.gameBlueprint?.title ?? project.meta.title ?? "";
  const out: string[] = [];
  for (const id of project.system.startActorIds ?? []) {
    const actor = project.database.actors.find((a) => a.id === id);
    if (!actor || fActors.get(id)?.name !== actor.name) continue;
    const gender = sharedChipGender(actor.characterResourceId ?? "", actor.characterIndex ?? 0);
    const pool = gender === "female" ? FEMALE_NAMES : MALE_NAMES;
    const start = hashText(`${seed}|${id}`) % pool.length;
    const name = Array.from({ length: pool.length }, (_, i) => pool[(start + i) % pool.length]!).find((n) => !used(n));
    if (!name) continue;
    const relabeled = renameSpeaker(project, actor.name, name);
    out.push(`${actor.name} 이름 → ${name}${relabeled ? ` (대사 화자 ${relabeled}줄)` : ""}`);
    actor.name = name;
    taken.add(name);
  }
  return out;
}

/** 이름을 바꾼 인물의 옛 이름을 화자로 쓴 대사(text.speaker)를 새 이름으로 — 안 그러면 대사창에 「주인공」이 남는다. 바꾼 줄 수. */
function renameSpeaker(project: Project, from: string, to: string): number {
  let n = 0;
  const visit = (node: unknown, depth = 0): void => {
    if (depth > 24 || !node || typeof node !== "object") return;
    if (Array.isArray(node)) { for (const item of node) visit(item, depth + 1); return; }
    const o = node as Obj;
    if (o.kind === "text" && typeof o.speaker === "string" && o.speaker.trim() === from) { o.speaker = to; n += 1; }
    for (const value of Object.values(o)) if (value && typeof value === "object") visit(value, depth + 1);
  };
  for (const map of Object.values(project.maps)) visit(map.events ?? []);
  visit(project.commonEvents ?? []);
  return n;
}

/** 칩의 구조화된 성별 메타데이터. */
function sharedChipGender(resourceId: string, index: number): string {
  const textureKey = findCharsetAsset(resourceId)?.textureKey ?? resourceId;
  return findNpcGraphicMatches("*").find((m) => m.entry.textureKey === textureKey && m.entry.characterIndex === index)?.entry.gender ?? "";
}

/**
 * 이 게임의 UI 모습 한 벌(project/uiLook.ts) — 대사창 · ESC 메뉴 · 전투 창 · 타이틀 로고/메뉴 · HUD 글꼴/판을 함께 정한다. 끝맺음마다 돈다(멱등).
 *  - 모델이 청사진의 look 에 적었으면 그것, 전에 입힌 것이 있으면 그것, 아니면 게임의 사실(칩셋 계열의 시대 · 전투 방식 · 대사 중심인가)에 맞는 후보에서
 *    게임 열쇠(seed)로 하나. 요청 글의 낱말은 읽지 않는다.
 *  - 축마다 아무도 고르지 않았을 때만 채운다 — 저자·모델이 직접 고른 대사창·메뉴·전투 창·로고는 그대로다(고른 축과 가장 많이 겹치는 세트가 고른다).
 * 전에는 ESC 메뉴 하나만 요청 글의 «추리·마왕·판타지» 낱말로 골랐다(대사창은 늘 유리, 전투 창은 늘 청색 도트 창).
 */
export function fillUiLook(project: Project, seed: string): string[] {
  const picked = pickUiLook(project, seed);
  const applied = applyUiLook(project, picked.look.id);
  if (!applied.length) return [];
  const why = picked.by === "blueprint" ? "청사진이 고름" : picked.by === "kept" ? "전에 고른 모습" : `${picked.facts.era ?? "시대 모름"} · ${picked.facts.combat}${picked.facts.talky ? " · 대사 중심" : ""} — 후보 ${picked.pool.join("/")}`;
  return [`UI 모습 → ${picked.look.id}(${picked.look.label}; ${why}): ${applied.join(" · ")}`];
}

/**
 * 프로젝트 기본 대화 방식(system.dialogueContainer) 반영 — 한 게임 안에서 하단 창과 말풍선을 섞지 않고 하나로 통일한다.
 *  - 청사진에 dialogueContainer:"balloon" 이 적혀 있으면 프로젝트 기본에 반영한다.
 *  - 안 적혀 있으면 기본(box)을 유지한다(말풍선 게임은 청사진·요청으로 일관되게 선택).
 */
export function fillDialogueContainer(project: Project, story = ""): string[] {
  if (project.gameBlueprint?.dialogueContainer === "balloon" && project.system.dialogueContainer !== "balloon") {
    project.system.dialogueContainer = "balloon";
    return ["대화 방식 → balloon(청사진 선택 — 게임 전체 말풍선 통일)"];
  }
  const asked = `${story}\n${project.gameBlueprint?.request ?? ""}`;
  if (
    project.system.dialogueContainer === undefined
    && /(?:말풍선|speech\s*bubble|balloon\s*dialogue)/iu.test(asked)
    && !/(?:말풍선\s*(?:말고|없이|제외|안\s*쓰|쓰지)|하단\s*대사창)/iu.test(asked)
  ) {
    project.system.dialogueContainer = "balloon";
    return ["대화 방식 → balloon(요청 반영 — 게임 전체 말풍선 통일)"];
  }
  return [];
}

// ── 미사용 공장 더미(actor_hero · enemy_slime) 정리 ─────────────────────────

const FACTORY_SLIME_ENEMY_IDS: ReadonlySet<string> = new Set([
  "enemy_slime",
  "enemy_fit_field_slime",
  "enemy_fit_midBoss_slime",
  "enemy_fit_boss_slime",
]);
const FACTORY_SLIME_TROOP_IDS: ReadonlySet<string> = new Set([
  "troop_slime",
  "troop_fit_field_slime",
  "troop_fit_midBoss_slime",
  "troop_fit_boss_slime",
]);

function walkObjects(node: unknown, visit: (o: Obj) => void, depth = 0): void {
  if (depth > 32 || !node || typeof node !== "object") return;
  if (Array.isArray(node)) {
    for (const item of node) walkObjects(item, visit, depth + 1);
    return;
  }
  const obj = node as Obj;
  visit(obj);
  for (const val of Object.values(obj)) {
    if (val && typeof val === "object") walkObjects(val, visit, depth + 1);
  }
}

/**
 * 새 게임 생성 과정에서 커스텀 파티·적·트룹이 저작된 뒤에도 남아 있는 미사용 공장 더미(`actor_hero`, `enemy_slime`/`troop_slime` 계열)를 정리한다.
 * - `jrpg4-01/03/05`: 커스텀 배우가 있는데 `system.startActorIds` 에 기본 `actor_hero`(people3#3 공주)가 남아 오프닝·기본 장비 누출이 발생했다.
 * - `jrpg4-02/03/04/05/06`: 실제 맵 전투에 쓰이지 않는 `enemy_slime` / `troop_slime` / `enemy_fit_*_slime` 이 DB 에 잔존했다.
 * 실제 이벤트·파티·전투에서 참조 중인 레코드는 절대 삭제하지 않는다(예: `jrpg4-01` 동굴 슬라임).
 */
export function pruneUnusedFactoryDummies(project: Project): string[] {
  const out: string[] = [];
  const f = factory();
  const factoryHero = f.database.actors.find((a) => a.id === "actor_hero");
  const actorHero = project.database.actors.find((a) => a.id === "actor_hero");
  const customActors = project.database.actors.filter((a) => a.id !== "actor_hero" && !a.id.startsWith("actor_cast_"));

  if (actorHero && factoryHero && customActors.length > 0) {
    const startIds = project.system.startActorIds ?? [];
    const sessionIds = (project.session?.partyActorIds ?? []).filter((id) => project.database.actors.some((a) => a.id === id));
    const heroIsStaleDefault =
      (actorHero.characterResourceId === factoryHero.characterResourceId && (actorHero.characterIndex ?? 0) === (factoryHero.characterIndex ?? 0))
      || actorHero.name === factoryHero.name;

    // 1) session.partyActorIds 에 이미 커스텀 파티가 채워졌는데 startActorIds 만 ['actor_hero'] 로 남은 경우 동기화
    if (startIds.length === 1 && startIds[0] === "actor_hero") {
      if (sessionIds.length > 0 && !sessionIds.includes("actor_hero")) {
        project.system.startActorIds = [...sessionIds];
        out.push(`시작 파티 동기화: 미사용 actor_hero → [${sessionIds.join(", ")}]`);
      } else if (heroIsStaleDefault) {
        const promoted = customActors.slice(0, 4).map((a) => a.id);
        project.system.startActorIds = promoted;
        if (project.session && (sessionIds.length === 0 || (sessionIds.length === 1 && sessionIds[0] === "actor_hero"))) {
          project.session.partyActorIds = [...promoted];
        }
        out.push(`미사용 기본 actor_hero 대신 커스텀 파티 [${promoted.join(", ")}] 로 시작 파티 승격`);
      }
    }

    // 2) startActorIds·session·이벤트 어디에도 참조되지 않으면 actor_hero 더미를 DB 에서 제거
    const inStart = (project.system.startActorIds ?? []).includes("actor_hero");
    const inSession = (project.session?.partyActorIds ?? []).includes("actor_hero");
    let referenced = inStart || inSession;
    if (!referenced) {
      const checkActorRef = (o: Obj): void => {
        if (referenced) return;
        if (o.actorId === "actor_hero" || o.leaderActorId === "actor_hero") referenced = true;
      };
      for (const map of Object.values(project.maps)) walkObjects(map.events ?? [], checkActorRef);
      walkObjects(project.commonEvents ?? [], checkActorRef);
      walkObjects(project.endings ?? [], checkActorRef);
      walkObjects(project.database.troops.map((t) => t.battleEventPages ?? []), checkActorRef);
    }
    if (!referenced) {
      project.database.actors = project.database.actors.filter((a) => a.id !== "actor_hero");
      for (const eq of project.database.equipment ?? []) {
        if (Array.isArray(eq.equippableActorIds)) eq.equippableActorIds = eq.equippableActorIds.filter((id) => id !== "actor_hero");
      }
      for (const item of project.database.items ?? []) {
        if (Array.isArray(item.usableActorIds)) item.usableActorIds = item.usableActorIds.filter((id) => id !== "actor_hero");
      }
      for (const cls of project.database.classes ?? []) {
        if (Array.isArray(cls.equipmentPermissions?.actorIds)) {
          cls.equipmentPermissions.actorIds = cls.equipmentPermissions.actorIds.filter((id) => id !== "actor_hero");
        }
      }
      out.push("미사용 기본 더미 actor_hero 정리");
    }
  }

  // 3) 실제 전투(맵 이벤트·조우표·스폰·공통 이벤트)에 쓰이지 않는 기본 슬라임 적/트룹 더미 정리
  const referencedTroopIds = new Set<string>();
  const collectTroopRefs = (o: Obj): void => {
    if ((o.kind === "battleProcessing" || o.kind === "battle") && typeof o.troopId === "string" && o.troopId) {
      referencedTroopIds.add(o.troopId);
    }
  };
  for (const map of Object.values(project.maps)) {
    walkObjects(map.events ?? [], collectTroopRefs);
    for (const enc of map.encounterTable ?? []) if (enc.troopId) referencedTroopIds.add(enc.troopId);
    for (const id of map.troopIds ?? []) if (id) referencedTroopIds.add(id);
    for (const sp of map.fieldSpawns ?? []) if (sp.troopId) referencedTroopIds.add(sp.troopId);
  }
  walkObjects(project.commonEvents ?? [], collectTroopRefs);

  const activeCustomTroopId = [...referencedTroopIds].find(
    (id) => !FACTORY_SLIME_TROOP_IDS.has(id) && project.database.troops.some((t) => t.id === id),
  );
  if (activeCustomTroopId) {
    const initTroop = project.system.initialTroopId;
    if (initTroop && FACTORY_SLIME_TROOP_IDS.has(initTroop) && !referencedTroopIds.has(initTroop)) {
      project.system.initialTroopId = activeCustomTroopId;
    }
    const keptTroopIds = new Set<string>([...referencedTroopIds, ...(project.system.initialTroopId ? [project.system.initialTroopId] : [])]);
    const beforeTroops = project.database.troops.length;
    project.database.troops = project.database.troops.filter(
      (t) => !FACTORY_SLIME_TROOP_IDS.has(t.id) || keptTroopIds.has(t.id),
    );
    const removedTroops = beforeTroops - project.database.troops.length;

    const referencedEnemyIds = new Set<string>();
    for (const t of project.database.troops) {
      for (const id of t.enemyIds ?? []) referencedEnemyIds.add(id);
      for (const m of t.members ?? []) if (m.enemyId) referencedEnemyIds.add(m.enemyId);
    }
    const collectEnemyRefs = (o: Obj): void => {
      if (typeof o.enemyId === "string" && o.enemyId) referencedEnemyIds.add(o.enemyId);
    };
    for (const map of Object.values(project.maps)) {
      walkObjects(map.events ?? [], collectEnemyRefs);
      walkObjects(map.fieldSpawns ?? [], collectEnemyRefs);
    }
    walkObjects(project.quests ?? [], collectEnemyRefs);

    const beforeEnemies = project.database.enemies.length;
    project.database.enemies = project.database.enemies.filter(
      (e) => !FACTORY_SLIME_ENEMY_IDS.has(e.id) || referencedEnemyIds.has(e.id),
    );
    const removedEnemies = beforeEnemies - project.database.enemies.length;
    if (removedTroops > 0 || removedEnemies > 0) {
      out.push(`미사용 기본 슬라임 더미 정리(적 ${removedEnemies}건 · 트룹 ${removedTroops}건)`);
    }
  }
  return out;
}

/**
 * 파티원의 경험치 곡선 불균형(34배 차이, JRPG R6 01)과 기본 직업 '전사'(class_hero) 오할당(JRPG R6 01·05·06)을 정리한다.
 * - 시작 파티 내 누군가가 축소된 경험치 곡선을 쓰는데 동료가 공장 기본 곡선(extra≥600, Lv1→2 필요 경험치 3배 초과)이면 주인공 곡선에 맞춘다.
 * - 마법·치유형 동료(지팡이 장비 · mind≥attack×1.25 · 치유/마법 스킬)나 비-판타지 세계관(사이버펑크·스팀펑크·조선·해적) 파티원이
 *   기본 '전사'(class_hero)에 머물러 있으면 세계관·역할에 맞는 고유 직업으로 보정한다. (판타지 기본 전사 주인공에는 0변경 — 멱등).
 */
export function reconcilePartyClassesAndExp(project: Project): string[] {
  const out: string[] = [];
  const partyIds = project.system.startActorIds ?? [];
  const party = partyIds
    .map((id) => project.database.actors.find((a) => a.id === id))
    .filter((a): a is NonNullable<typeof a> => Boolean(a));
  if (!party.length) return out;

  // 1) 경험치 곡선 동기화: 파티 내 최소 Lv1→2 필요 경험치 곡선 대비 3배 초과하는 공장 기본 곡선(extra≥600) 동료를 동기화.
  if (party.length >= 2) {
    const step12 = (actor: (typeof party)[number]): number => {
      const c = normalizeActorRecord(actor).expCurve;
      return totalExpForLevel(c, 2) - totalExpForLevel(c, 1);
    };
    let refActor = party[0]!;
    let minNeed = step12(refActor);
    for (const actor of party.slice(1)) {
      const need = step12(actor);
      if (need > 0 && need < minNeed) {
        minNeed = need;
        refActor = actor;
      }
    }
    const refCurve = normalizeActorRecord(refActor).expCurve;
    if (minNeed > 0 && refCurve.extra < 400) {
      for (const actor of party) {
        if (actor.id === refActor.id) continue;
        const cur = normalizeActorRecord(actor).expCurve;
        const need = step12(actor);
        if (cur.extra >= 600 && need > minNeed * 3) {
          actor.expCurve = { ...refCurve };
          out.push(`경험치 곡선 균형 보정: ${actor.name} extra ${cur.extra}→${refCurve.extra} (필요 ${need}→${minNeed})`);
        }
      }
    }
  }

  // 2) 마법·치유 동료 및 비-판타지 세계관 파티원의 기본 '전사'(class_hero) 오할당 보정.
  const heroClass = project.database.classes.find((c) => c.id === "class_hero");
  const isDefaultWarrior = (classId: string | undefined): boolean =>
    classId === "class_hero" && (heroClass?.name?.trim() === "전사" || heroClass?.name?.trim() === "용사");
  const mapTilesets = Object.values(project.maps ?? {}).map((m) => String(m?.tilesetId ?? ""));
  const isCyber = mapTilesets.some((id) => /(?:cyberpunk|sf_station)/iu.test(id));
  const isSteampunk = mapTilesets.some((id) => /steampunk/iu.test(id));
  const isJoseon = mapTilesets.some((id) => /joseon/iu.test(id));
  const isPirate = mapTilesets.some((id) => /pirate/iu.test(id));
  const leadCommands = heroClass?.battleCommands?.filter((cmd) => cmd.kind !== "escape")
    ?? project.database.classes[0]?.battleCommands;

  const ensureClass = (id: string, name: string): string => {
    const existing = project.database.classes.find((c) => c.id === id || c.name.trim() === name);
    if (existing) return existing.id;
    project.database.classes.push(normalizeClassRecord({
      id,
      name,
      ...(leadCommands?.length ? { battleCommands: structuredClone(leadCommands) } : {}),
      ...(heroClass?.skillIds?.length ? { skillIds: [...heroClass.skillIds] } : {}),
      ...(heroClass?.learnedSkills?.length ? { learnedSkills: structuredClone(heroClass.learnedSkills) } : {}),
      ...(heroClass?.equipmentPermissions ? { equipmentPermissions: structuredClone(heroClass.equipmentPermissions) } : {}),
      ...(heroClass?.parameterCurves ? { parameterCurves: structuredClone(heroClass.parameterCurves) } : {}),
    }));
    return id;
  };

  for (const [idx, actor] of party.entries()) {
    if (!isDefaultWarrior(actor.classId)) continue;
    const weapon = actor.initialEquipment?.weapon
      ? project.database.equipment.find((e) => e.id === actor.initialEquipment?.weapon)
      : undefined;
    const weaponName = weapon?.name ?? "";
    const atk1 = actor.parameterCurves?.attack?.[0] ?? 0;
    const mind1 = actor.parameterCurves?.mind?.[0] ?? 0;
    const mp1 = actor.parameterCurves?.maxMp?.[0] ?? 0;
    const actorHint = `${actor.name} ${actor.nickname ?? ""} ${weaponName}`;
    const skillNames = (actor.learnedSkills ?? [])
      .map((s) => project.database.skills.find((sk) => sk.id === s.skillId)?.name ?? "")
      .join(" ");
    const isHealer = /(?:치유|회복|성직|사제|힐|성녀|무녀|healer|cleric|priest)/iu.test(`${actorHint} ${skillNames}`);
    const isCaster = isHealer
      || /(?:지팡이|스태프|완드|로드|마도서|부적|마법|마도|술사|staff|wand|rod|mage)/iu.test(actorHint)
      || (atk1 > 0 && mind1 >= atk1 * 1.25 && mp1 >= 18);

    if (isCyber) {
      const target = idx === 0 || /(?:넷러너|해커|덱|시그널|deck|netrunner)/iu.test(actorHint)
        ? ensureClass("class_auto_netrunner", "넷러너")
        : ensureClass("class_auto_cyber_merc", "사이버 용병");
      actor.classId = target;
      out.push(`사이버펑크 직업 보정: ${actor.name} class_hero(전사) → ${target}`);
    } else if (isSteampunk) {
      const target = /(?:수사|탐정|조사|검사도|detective|investigator)/iu.test(actorHint)
        ? ensureClass("class_auto_investigator", "수사관")
        : idx === 0
          ? ensureClass("class_auto_engineer", "증기 기술자")
          : ensureClass("class_auto_investigator", "수사관");
      actor.classId = target;
      out.push(`스팀펑크 직업 보정: ${actor.name} class_hero(전사) → ${target}`);
    } else if (isJoseon) {
      const target = isHealer || idx > 0
        ? ensureClass("class_auto_shaman", "무녀")
        : ensureClass("class_auto_exorcist", "퇴마사");
      actor.classId = target;
      out.push(`조선 직업 보정: ${actor.name} class_hero(전사) → ${target}`);
    } else if (isPirate) {
      const target = idx === 0
        ? ensureClass("class_auto_pirate_captain", "해적 선장")
        : ensureClass("class_auto_navigator", "항해사");
      actor.classId = target;
      out.push(`해적 직업 보정: ${actor.name} class_hero(전사) → ${target}`);
    } else if (idx > 0 && isCaster) {
      const target = isHealer
        ? ensureClass("class_auto_healer", "치유사")
        : ensureClass("class_auto_mage", "마도사");
      actor.classId = target;
      out.push(`마법·치유 동료 직업 보정: ${actor.name} class_hero(전사) → ${target}`);
    }
  }
  return out;
}
