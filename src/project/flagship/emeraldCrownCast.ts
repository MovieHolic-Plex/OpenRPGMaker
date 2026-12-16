// 아스트라 호라이즌 등장인물 배선:
// - 정통 GBA 포켓몬 스타일: 오버월드 일반 대화에는 화면을 가리는 VN식 대형 흉상을 띄우지 않고,
//   머리 위 도트 이모트(! / ? / ♪ / ♥) + 하단 2줄 대사로 경쾌한 필드 템포를 유지한다.
// - 1:1 64×64 흉상은 오프닝 박사 소개(astraOpening.ts)와 주요 트레이너 전투 직전 VS 컷인(emeraldTrainerIntro.ts)에서 빛난다.
// - 전투 전신은 트레이너 소개(battle-trainers/astra_<id>, 주인공 뒷모습 astra_hero)에 배선한다.
import { ASTRA_CAST_EXPRESSIONS, astraCastBustId, type AstraCastExpression, type AstraCastId } from "@/assets/astraCast";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import type { EmoteKind } from "@/project/emotes";
import type { Command, Project } from "@/project/types";

const SPEAKERS: readonly [RegExp, AstraCastId][] = [
  [/^엄마$/u, "mom"],
  [/^(?:한별 박사|천문박사)$/u, "professor"],
  [/(^|· |라이벌 )나루$/u, "naru"],
  [/^센터 직원$/u, "nurse"],
  [/(^|· |관장 )유림$/u, "yurim"],
  [/(^|· |단장 )무영$/u, "muyeong"],
  [/^(?:조무래기|정찰원|요원)\s/u, "agent"],
];
const castOf = (speaker: string | undefined): AstraCastId | undefined => speaker ? SPEAKERS.find(([re]) => re.test(speaker.trim()))?.[1] : undefined;

/** 대사 내용으로 표정을 고른다. 그 인물에게 없는 표정이면 기본. */
export function astraCastExpression(cid: AstraCastId, body: string): AstraCastExpression {
  const pick = (e: AstraCastExpression): AstraCastExpression => ASTRA_CAST_EXPRESSIONS[cid].includes(e) ? e : "base";
  if (/용서 못|가만두지|방해하지|감히|비켜|화가 나/u.test(body)) return pick("angry");
  if (/뭐\?|뭐라고|어머|설마|헉|깜짝|!\?/u.test(body)) return pick("surprised");
  // 「건강해졌어요」의 「졌」은 슬픔이 아니다 — 낱말 처음의 「졌」만(「으으, 졌다!」).
  if (/(?<![가-힣])졌|아쉽|미안|슬프|흑/u.test(body)) return pick("sad");
  if (/이번엔|이길 거|지지 않|각오|승부|덤벼|보여 줘|보여 줄래|시작하자/u.test(body)) return pick("determined");
  if (/하하|헤헤|좋아|반가|축하|고마|잘했|대단|최고|어서 오세요|기뻐|환영|건강해|기운을 되찾|이겼다|챔피언은 너|멋진/u.test(body)) return pick("happy");
  if (/…|\.\.\./u.test(body)) return pick("serious");
  return "base";
}

function emoteForFieldLine(cid: AstraCastId, body: string): EmoteKind | undefined {
  if (/용서 못|가만두지|방해하지|비켜|승부|덤벼|각오|보여 줘|보여 줄래|시작하자/u.test(body)) return "exclamation";
  if (/뭐\?|뭐라고|어머|설마|헉|깜짝|!\?/u.test(body)) return "question";
  if (cid === "nurse" && /건강해|기운을 되찾|회복/u.test(body)) return "heart";
  if (/일어났니|왔구나|반가|환영|어서 오세요|축하|고마|잘했|최고|하하|헤헤/u.test(body)) return "music";
  return undefined;
}

/** 필드 대화 목록에 포켓몬식 정수리 이모트(! / ? / ♪ / ♥)를 가볍게 끼운다(VN 흉상 팝업 제거). */
function annotateFieldEmotes(list: Command[], eventId: string): void {
  let emoted = false;
  for (let i = 0; i < list.length; i++) {
    const command = list[i]! as Command & Record<string, unknown>;
    const nested: Command[][] = [];
    for (const value of Object.values(command)) {
      if (Array.isArray(value) && value.length && typeof value[0] === "object" && value[0] && "kind" in value[0]) nested.push(value as Command[]);
      else if (Array.isArray(value)) for (const option of value) if (option && typeof option === "object" && Array.isArray((option as { branch?: unknown }).branch)) nested.push((option as { branch: Command[] }).branch);
    }
    for (const inner of nested) annotateFieldEmotes(inner, eventId);
    if (command.kind === "showEmote") { emoted = true; continue; }
    if (command.kind !== "text" || emoted) continue;
    const cid = castOf(command.speaker);
    if (!cid) continue;
    const emote = emoteForFieldLine(cid, command.body);
    if (!emote) continue;
    list.splice(i, 0, { kind: "showEmote", target: { eventId }, emote, durationMs: 680 });
    i += 1;
    emoted = true;
  }
}

const TRAINER_FRONTS: Readonly<Record<string, string>> = {
  naru: "astra_naru",
  yurim: "astra_yurim",
  muyeong: "astra_muyeong",
};

/** 같은 인물의 걷기 칩: ScarloxyPeople19 (char-gen-v3 · gpt-6.3-astra medium 전용 8인 시트)
 *  0 주인공 · 1 나루 · 2 천문박사 · 3 유림 · 4 무영 · 5 밤막회사 요원 · 6 센터 직원 · 7 엄마 */
export const ASTRA_CAST_CHIP_SHEET = "oprn-charset-scarloxy-people19";
const ASTRA_CAST_CHIP_TEXTURE = "tex_oprn_charset_scarloxy_people19";
const CHIP_SLOT: readonly [RegExp, number][] = [
  [/^(?:ah_lab_rival|ah_silvana_naru|ah_shrine_naru)$/u, 1],
  [/^(?:mx_map_lab_professor|ah_lab_professor)$/u, 2],
  [/^ah_gym_leader_yurim$/u, 3],
  [/^ah_shrine_muyeong$/u, 4],
  [/^(?:ev_r1_scout|ev_cave_guard)$/u, 5],
  [/_center_nurse(_sprite)?$/u, 6],
  [/^(?:mx_map_home_house_resident|ah_home_mom)$/u, 7],
];

function dressChips(project: Project): void {
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      const slot = CHIP_SLOT.find(([re]) => re.test(event.id))?.[1];
      if (slot === undefined) continue;
      for (const page of event.pages ?? []) {
        if (!page.graphic?.sprite) continue;
        page.graphic = { ...page.graphic, sprite: { type: "bundled", id: ASTRA_CAST_CHIP_TEXTURE }, pattern: charsetFrameIndex({ characterIndex: slot, direction: page.graphic.direction ?? "down", pattern: 1 }) };
      }
    }
  }
  const hero = project.database.actors[0];
  if (hero) {
    hero.characterResourceId = ASTRA_CAST_CHIP_SHEET;
    hero.characterIndex = 0;
    hero.faceResourceId = astraCastBustId("hero", "base");
  }
}

export function castTheAstraHorizon(project: Project): void {
  dressChips(project);
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      const pages = event.pages ?? [];
      if (!JSON.stringify(pages).match(/"speaker":"[^"]*(엄마|한별 박사|천문박사|나루|센터 직원|유림|무영|조무래기 |정찰원 |요원 )/u)) continue;
      for (const page of pages) annotateFieldEmotes(page.commands as Command[], event.id);
    }
  }
  // 트레이너 소개 그림: 그 인물이 거는 승부(무리 이름이 아니라 이벤트 id 로 찾는다).
  const troopFor: Readonly<Record<string, AstraCastId>> = {
    mx_troop_mx_map_lab_rival: "naru",
    mx_troop_mx_map_grove_rival: "naru",
    mx_troop_mx_map_grove_gym_leader: "yurim",
    mx_troop_mx_map_observatory_boss: "muyeong",
    mx_troop_mx_map_league_0_league_challenge: "naru",
    ah_troop_lab_rival: "naru",
    ah_troop_lab_rival_fire: "naru",
    ah_troop_lab_rival_water: "naru",
    ah_troop_lab_rival_grass: "naru",
    ah_troop_mid_rival_fire: "naru",
    ah_troop_mid_rival_water: "naru",
    ah_troop_mid_rival_grass: "naru",
    ah_troop_gym_yurim: "yurim",
    ah_troop_shrine_muyeong: "muyeong",
    ah_troop_shrine_naru: "naru",
    ah_troop_shrine_naru_fire: "naru",
    ah_troop_shrine_naru_water: "naru",
    ah_troop_shrine_naru_grass: "naru",
  };
  // 이름 있는 인물이 아닌 트레이너도 이 게임 전용 앞모습으로(공용 boy·hiker 등은 매끈한 그림이라 새 그림과 어긋났다, 2026-10-21 Opus 검수).
  const genericFront: Readonly<Record<string, string>> = {
    mx_troop_mx_map_meadow_trainer_0: "astra_stroll_boy",
    mx_troop_mx_map_meadow_trainer_1: "astra_researcher",
    mx_troop_mx_map_meadow_trainer_2: "astra_tamer",
    mx_troop_mx_map_grove_gym_grunt_0: "astra_vine_keeper",
    mx_troop_mx_map_grove_gym_grunt_1: "astra_gardener",
    mx_troop_mx_map_grove_gym_grunt_2: "astra_trainee",
    ah_troop_route1_boy: "astra_stroll_boy",
    ah_troop_route1_scout: "astra_agent",
    ah_troop_route1_tamer: "astra_tamer",
    ah_troop_woods_gardener: "astra_gardener",
    ah_troop_gym_vine: "astra_vine_keeper",
    ah_troop_gym_trainee: "astra_trainee",
    ah_troop_cave_guard: "astra_agent",
  };
  for (const troop of project.database.troops) {
    const cid = troopFor[troop.id];
    if (cid && troop.trainerBattle) troop.trainerSprite = { ...(troop.trainerSprite ?? {}), front: TRAINER_FRONTS[cid]! };
    const generic = genericFront[troop.id];
    if (generic && troop.trainerBattle) troop.trainerSprite = { ...(troop.trainerSprite ?? {}), front: generic };
    // 주인공 전투 뒷모습: 옛 그림(머리띠·조끼)은 우리 주인공이 아니었다 — char-gen 으로 그린 별 모자·남색 재킷 뒷모습과 던지기 4칸(public/assets/battle-trainers/astra_hero).
    if (troop.trainerBattle && troop.trainerSprite) troop.trainerSprite = { ...troop.trainerSprite, back: "astra_hero", backThrow: "astra_hero" };
  }
}
