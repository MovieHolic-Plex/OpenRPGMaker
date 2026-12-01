import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { pickTroops } from "@/editor/tools/jrpgVolumeTools";
import { fieldBattleStrain } from "@/ai/v2/story/fieldBattleStrain";
import { isGenericMonsterGraphicQuery, pickNpcGraphic, charsetGraphicKey } from "@/assets/charsetQuery";
import { pickPixelMonsterId } from "@/editor/aiDatabaseGeneration";
import { runTool } from "@/editor/tools/toolRunner";
import { preCheck } from "@/ai/v2/loop/argGuard";
import { nextAfterFailure } from "@/ai/v2/loop/nextCall";
import { simulateBattle } from "@/battle/simulate";
import { PIXEL_ENEMY_PORTRAIT_URLS } from "@/assets/pixelEnemyPortraits";
import { isCurrentMonsterArt } from "@/assets/currentMonsterArt";
import { biomeEnemyRank, inferFieldBiome, isBossLikeTroop, type FieldBiome } from "@/project/fieldMonsterBiome";
import type { Project } from "@/project/types";

function leadEnemyOf(project: Project, troopId: string) {
  const troop = project.database.troops.find((t) => t.id === troopId);
  const eid = troop?.members?.[0]?.enemyId ?? troop?.enemyIds?.[0];
  return eid ? project.database.enemies.find((e) => e.id === eid) : undefined;
}

function isSlimeEnemy(enemy: { id?: string; name?: string; monsterResourceId?: string } | undefined): boolean {
  if (!enemy) return false;
  return /(?:slime|ooze|슬라임|점액)/iu.test(`${enemy.id ?? ""} ${enemy.name ?? ""} ${enemy.monsterResourceId ?? ""}`);
}

function createFieldProject(mapName: string, mapId = "map_wild_field"): { project: Project; mapId: string } {
  const project = createBlankProject();
  const w = 24;
  const h = 18;
  const srcMap = Object.values(project.maps)[0]!;
  project.maps[mapId] = {
    ...structuredClone(srcMap),
    id: mapId,
    name: mapName,
    width: w,
    height: h,
    lowerTiles: new Array(w * h).fill(0),
    upperTiles: new Array(w * h).fill(-1),
    events: [],
    locations: [],
    structurePlacements: [],
  };
  project.startMapId = mapId;
  project.startPos = { x: 2, y: 2 };
  return { project, mapId };
}

describe("monster slime fallback & biome-fit placement fixes", () => {
  it("A. 기본 DB 트룹이 다양한 비슬라임 종을 포함하고 숲 말벌 무리 선두가 슬라임이 아니다", () => {
    const project = createBlankProject();
    expect(project.database.troops.length).toBe(13);

    const hornets = project.database.troops.find((t) => t.id === "troop_forest_hornets");
    expect(hornets).toBeDefined();
    const hornetLead = leadEnemyOf(project, "troop_forest_hornets");
    expect(isSlimeEnemy(hornetLead)).toBe(false);

    const bee = project.database.troops.find((t) => t.id === "troop_giant_bee");
    expect(bee?.enemyIds).toEqual(["enemy_bee_giant"]);

    const nonSlimeTroops = project.database.troops.filter((t) => !isSlimeEnemy(leadEnemyOf(project, t.id)));
    expect(nonSlimeTroops.length).toBeGreaterThanOrEqual(11);

    const batSim = simulateBattle({
      project,
      troopId: "troop_wild_bat",
      heroLevel: 1,
      partyActorIds: project.system.startActorIds,
      n: 20,
      seed: 11,
      useSkills: true,
    });
    expect(batSim.winRate).toBe(1);
  });

  it("B1. pickTroops는 맵 바이옴에 맞는 비슬라임 잡몹을 우선 고르며 선두 그림 중복이 없다", () => {
    // 1) 들판/가도 맵 → 늑대·멧돼지·거대 벌 등 들판 몬스터가 먼저(동굴 박쥐·유령이 1등으로 오지 않음)
    const { project: plainsProj, mapId: plainsId } = createFieldProject("남쪽 초원 가도", "map_plains");
    const plainsPicked = pickTroops(plainsProj, undefined, plainsProj.maps[plainsId]);
    expect(plainsPicked.field.length).toBeGreaterThanOrEqual(3);
    const plainsFirstLead = leadEnemyOf(plainsProj, plainsPicked.field[0]!);
    expect(isSlimeEnemy(plainsFirstLead)).toBe(false);
    expect(biomeEnemyRank(plainsFirstLead, "plains")).toBeGreaterThanOrEqual(0);

    // 2) 동굴 맵 → 동굴 박쥐·동굴 거미 등 동굴 몬스터가 먼저
    const { project: caveProj, mapId: caveId } = createFieldProject("어두운 수정 동굴", "map_cave");
    const cavePicked = pickTroops(caveProj, undefined, caveProj.maps[caveId]);
    const caveFirstLead = leadEnemyOf(caveProj, cavePicked.field[0]!);
    expect(biomeEnemyRank(caveFirstLead, "cave")).toBeGreaterThanOrEqual(0);

    // 선두 그림(monsterResourceId) 중복 없음
    const arts = plainsPicked.field.map((id) => leadEnemyOf(plainsProj, id)?.monsterResourceId ?? id);
    expect(new Set(arts).size).toBe(arts.length);

    // 하위 호환: 슬라임 트룹만 남은 DB에서는 슬라임을 정상 반환
    const slimeOnly = createBlankProject();
    slimeOnly.database.troops = slimeOnly.database.troops.filter((t) => isSlimeEnemy(leadEnemyOf(slimeOnly, t.id)));
    const fallback = pickTroops(slimeOnly, undefined);
    expect(fallback.field.length).toBeGreaterThanOrEqual(1);
  });

  it("B2. fieldBattleStrain 경고 안내가 맵 바이옴에 어울리는 몬스터를 추천한다", () => {
    const { project: before, mapId } = createFieldProject("북쪽 들판");
    const after = structuredClone(before);
    const ctx = { project: after, assistantRun: true };
    const placed = runTool(ctx, "place_field_enemy", {
      mapId,
      x: 12,
      y: 9,
      troopId: "troop_dragon",
      behavior: "stationary",
    });
    expect(placed.ok).toBe(true);

    const findings = fieldBattleStrain(before, ctx.project, "들판에 약한 몬스터를 깔아줘");
    expect(findings.length).toBeGreaterThan(0);
    const msg = findings.map((f) => f.ko).join("\n");
    expect(msg).toContain("들판·초원");
    expect(msg).toContain("enemy_wolf_grey");
  });

  it("C1. charsetQuery에서 범용 몬스터 질의는 시드·avoidKeys로 분산되고 슬라임 질의는 슬라임을 유지한다", () => {
    expect(isGenericMonsterGraphicQuery("몬스터")).toBe(true);
    expect(isGenericMonsterGraphicQuery("monster")).toBe(true);
    expect(isGenericMonsterGraphicQuery("슬라임")).toBe(false);

    const avoid = new Set<string>();
    const keys: string[] = [];
    for (let i = 0; i < 5; i += 1) {
      const picked = pickNpcGraphic("몬스터", { avoidKeys: avoid, seed: `field:${i * 3},${i * 2}` });
      expect(picked).not.toBeNull();
      const key = charsetGraphicKey(picked!);
      keys.push(key);
      avoid.add(key);
    }
    expect(new Set(keys).size).toBe(5);
    expect(keys.every((k) => k === "tex_easyrpg_charset_monster1#0")).toBe(false);

    const exactSlime = pickNpcGraphic("슬라임", { seed: "field:9,9" });
    expect(exactSlime ? charsetGraphicKey(exactSlime) : "").toBe("tex_easyrpg_charset_monster1#0");
  });

  const biomeCases: readonly { name: string; expectedBiome: FieldBiome; forbidden: RegExp }[] = [
    { name: "북쪽 들판", expectedBiome: "plains", forbidden: /(?:bat|ghost|skeleton|dragon|golem|crab|scorpion)/iu },
    { name: "속삭이는 숲", expectedBiome: "forest", forbidden: /(?:ghost|skeleton|dragon|golem|scorpion|crab)/iu },
    { name: "어두운 동굴", expectedBiome: "cave", forbidden: /(?:dragon|boar|scorpion|crab|wolf)/iu },
    { name: "오래된 묘지 폐허", expectedBiome: "crypt", forbidden: /(?:boar|bee|crab|scorpion|dragon)/iu },
    { name: "붉은 모래 사막", expectedBiome: "desert", forbidden: /(?:bat|ghost|wolf|boar|crab|dragon)/iu },
    { name: "하얀 설원 고개", expectedBiome: "snow", forbidden: /(?:scorpion|boar|bee|crab|dragon)/iu },
  ];

  it.each(biomeCases)(
    "C2. [$expectedBiome] $name 에 환경과 어울리는 4종 비슬라임 몬스터가 밸런스까지 맞춰 깔린다",
    (tc) => {
      const coords = [
        { x: 7, y: 5 },
        { x: 15, y: 5 },
        { x: 7, y: 12 },
        { x: 15, y: 12 },
      ];
      const { project, mapId } = createFieldProject(tc.name, `map_${tc.expectedBiome}`);
      expect(inferFieldBiome(project, project.maps[mapId])).toBe(tc.expectedBiome);
      const ctx = { project, assistantRun: true };
      const placedTroops: string[] = [];
      const placedLeads: string[] = [];

      for (const { x, y } of coords) {
        const res = runTool(ctx, "place_field_enemy", {
          mapId,
          x,
          y,
          graphic: { query: "몬스터" },
          behavior: "stationary",
        });
        expect(res.ok, `${tc.name}: ${res.summary}`).toBe(true);
        const evId = String((res.data as { eventId?: string } | undefined)?.eventId ?? "");
        const ev = ctx.project.maps[mapId]!.events.find((e) => e.id === evId);
        const match = /"troopId":"([^"]+)"/u.exec(JSON.stringify(ev?.pages ?? []));
        const tid = match?.[1] ?? "";
        expect(tid).toBeTruthy();
        placedTroops.push(tid);

        const troop = ctx.project.database.troops.find((t) => t.id === tid)!;
        expect(isBossLikeTroop(ctx.project, troop), `${tc.name} placed boss ${tid}`).toBe(false);

        const lead = leadEnemyOf(ctx.project, tid);
        expect(lead, `${tc.name} lead for ${tid}`).toBeDefined();
        expect(isSlimeEnemy(lead), `${tc.name} placed slime ${lead?.id}`).toBe(false);
        expect(biomeEnemyRank(lead, tc.expectedBiome), `${tc.name} incompatible foe ${lead?.id} (${lead?.name})`).toBeGreaterThanOrEqual(0);
        expect(`${lead!.id} ${lead!.monsterResourceId ?? ""}`, `${tc.name} forbidden foe`).not.toMatch(tc.forbidden);
        placedLeads.push(`${lead!.name}(${lead!.monsterResourceId})`);
      }

      // 4마리 모두 서로 다른 종
      expect(new Set(placedTroops).size, `${tc.name}: ${placedLeads.join(", ")}`).toBe(4);

      // 시작 파티 Lv1이 실제로 이길 수 있는 잡몹 세기로 자동 조율됐는지 시뮬레이션 검증
      const sim = simulateBattle({
        project: ctx.project,
        troopId: placedTroops[0]!,
        heroLevel: 1,
        partyActorIds: ctx.project.system.startActorIds,
        n: 12,
        seed: 11,
        useSkills: true,
      });
      expect(sim.winRate, `${tc.name} Lv1 winRate vs ${placedTroops[0]}`).toBe(1);
    },
  );

  it("D1. argGuard와 nextCall의 적 후보는 슬라임만 잘라 주지 않고 비슬라임 종을 포함한다", () => {
    const project = createBlankProject();
    const guard = preCheck("upsert_troop", undefined, { troop: { id: "troop_custom", name: "새 무리", enemyIds: [] } }, project);
    expect(guard.kind).toBe("reject");
    if (guard.kind === "reject") {
      expect(guard.message).not.toMatch(/Candidates:\s*enemy_slime\([^)]*\),\s*enemy_meadow_slime\([^)]*\),\s*enemy_slime_blue/);
      expect(guard.message).toMatch(/Candidates:\s*enemy_(?!slime|meadow_slime)/);
    }

    const next = nextAfterFailure(
      "upsert_troop",
      { troop: { id: "troop_custom", name: "새 무리", enemyIds: [] } },
      "트룹에는 최소 1마리의 적이 필요합니다",
      project,
      new Set(["upsert_troop"]),
    );
    expect(next).toBeDefined();
    const firstSuggested = ((next?.args as { troop?: { enemyIds?: string[] } })?.troop?.enemyIds ?? [])[0];
    expect(firstSuggested).toBeTruthy();
    expect(firstSuggested).not.toContain("slime");
  });

  it("D2. pickPixelMonsterId는 미매칭 이름에 대해 단일 슬라임 폴백 대신 표준 비슬라임 풀에서 결정적 분산 선택을 한다", () => {
    const names = ["심연의 파수꾼", "별빛 포식자", "황혼의 추적자", "차원의 기생체", "태엽 침입자"];
    const picked = names.map((name) => pickPixelMonsterId("nonexistent-id", name));
    for (const id of picked) {
      expect(PIXEL_ENEMY_PORTRAIT_URLS[id]).toBeTruthy();
      expect(isCurrentMonsterArt(id), `${id} should be standard monster art`).toBe(true);
      expect(id).not.toBe("generated-enemy-slime-green");
    }
    expect(new Set(picked).size).toBeGreaterThanOrEqual(3);
    expect(pickPixelMonsterId("nonexistent-id", "심연의 파수꾼")).toBe(picked[0]);
    expect(pickPixelMonsterId("", "독 슬라임")).toContain("slime");
  });

  it("E1. inferFieldBiome은 영문 부분문자열 오매칭을 막고 부유섬을 하늘 바이옴으로 분류한다", () => {
    const project = createBlankProject();
    const base = Object.values(project.maps)[0]!;

    const modernTilesetId = Object.keys(project.tilesets).find((id) => /modern/iu.test(id)) ?? base.tilesetId;
    const scifiTilesetId = Object.keys(project.tilesets).find((id) => /scifi|steampunk|cyberpunk/iu.test(id)) ?? base.tilesetId;

    expect(inferFieldBiome(project, { ...base, name: "Abandoned Office", tilesetId: modernTilesetId })).toBe("modern");
    expect(inferFieldBiome(project, { ...base, name: "Research Facility", tilesetId: scifiTilesetId })).toBe("scifi-steam");
    expect(inferFieldBiome(project, { ...base, name: "하늘 부유섬" })).toBe("sky");
    expect(inferFieldBiome(project, { ...base, name: "Floating Island" })).toBe("sky");
    expect(inferFieldBiome(project, { ...base, name: "해안 섬" })).toBe("water");
    expect(inferFieldBiome(project, { ...base, name: "Pirate Island" })).toBe("water");
  });

  it("E2. 보스 트룹만 남았을 때 일반 몬스터 요청은 보스를 폴백으로 깔지 않고 거부한다(명시 troopId는 허용)", () => {
    const { project, mapId } = createFieldProject("북쪽 들판");
    const bossTroop = project.database.troops.find((t) => isBossLikeTroop(project, t))!;
    expect(bossTroop).toBeDefined();
    project.database.troops = [bossTroop];
    project.database.enemies = project.database.enemies.filter((e) => bossTroop.enemyIds.includes(e.id));

    const ctx = { project };
    const genericRes = runTool(ctx, "place_field_enemy", {
      mapId,
      name: "들판 몬스터",
      x: 6,
      y: 6,
      graphic: { query: "몬스터" },
      behavior: "stationary",
    });
    expect(genericRes.ok).toBe(false);
    expect(genericRes.issues?.map((i) => i.code)).toContain("troop-not-found");

    const explicitRes = runTool(ctx, "place_field_enemy", {
      mapId,
      name: "보스",
      x: 8,
      y: 6,
      troopId: bossTroop.id,
      behavior: "stationary",
    });
    expect(explicitRes.ok, explicitRes.summary).toBe(true);
  });
});
