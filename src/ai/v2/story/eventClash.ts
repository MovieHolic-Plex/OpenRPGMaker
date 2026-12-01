// 조수 v2 — add_event 의 clash(근접 다툼·결투·동시 다인 난투) 비트 계획기.
// events.ts 비대화를 막기 위해 페어 구성·거리 접근(2웨이브)·도달 검증을 분리한다.
import { chebyshev } from "@/project/staging/approach";
import type { EventBeat } from "../shared/types";
import { PLAYER, type StageSim } from "./eventStage";
import { dirTo } from "./eventWalks";

export type ClashBeatInput = Extract<EventBeat, { do: "clash" }>;

export interface ClashPlanContext {
  readonly sim: StageSim;
  readonly out: Record<string, unknown>[];
  readonly warnings: string[];
  readonly effects: string[];
  readonly keyOf: (who: string) => string | undefined;
  readonly ensureActor: (who: string, beatIndex: number) => string | undefined;
  readonly idFor: (key: string) => string;
}

export function planClashBeat(b: ClashBeatInput, beatIndex: number, ctx: ClashPlanContext): void {
  const { sim, out, warnings, effects, keyOf, ensureActor, idFor } = ctx;
  const rawNames = [b.a, b.b, ...(b.fighters ?? [])]
    .filter((n): n is string => typeof n === "string" && n.trim() !== "");
  const uniqueNames: string[] = [];
  const seenFolded = new Set<string>();
  for (const n of rawNames) {
    const folded = n.trim().toLowerCase();
    if (seenFolded.has(folded)) continue;
    seenFolded.add(folded);
    // prepass(actorIds) 가 원문 키로 저장하므로 공백이 있어도 원문을 유지해 기존 NPC 를 재사용한다.
    uniqueNames.push(n);
    if (uniqueNames.length >= 8) break;
  }
  if (uniqueNames.length < 2) {
    warnings.push("clash: 최소 2명의 인물이 필요하다(a·b 또는 fighters).");
    return;
  }

  const resolved: Array<{ name: string; key: string }> = [];
  const seenKeys = new Set<string>();
  for (const name of uniqueNames) {
    const key = keyOf(name) ?? ensureActor(name, beatIndex);
    if (!key || seenKeys.has(key)) continue;
    seenKeys.add(key);
    resolved.push({ name, key });
  }
  if (resolved.length < 2) {
    warnings.push(`clash: 싸울 인물(${uniqueNames.join(", ")})을 찾지 못했다.`);
    return;
  }

  // 2명 → 1쌍, 3명 → (0,1)+(2,1), 4~8명 → 분리된 쌍 (0,1),(2,3),… (+홀수 꼬리는 0번과 연결)
  type FighterRef = { name: string; key: string };
  type PairSpec = { a: FighterRef; b: FighterRef; overlap: boolean };
  const pairSpecs: PairSpec[] = [];
  if (resolved.length === 3) {
    pairSpecs.push({ a: resolved[0]!, b: resolved[1]!, overlap: false }, { a: resolved[2]!, b: resolved[1]!, overlap: true });
  } else {
    for (let k = 0; k + 1 < resolved.length; k += 2) {
      pairSpecs.push({ a: resolved[k]!, b: resolved[k + 1]!, overlap: false });
    }
    if (resolved.length % 2 === 1) {
      pairSpecs.push({ a: resolved[resolved.length - 1]!, b: resolved[0]!, overlap: true });
    }
  }

  // 1) 다인 난투에서 멀리 떨어진 추가 페어 기준 인물을 먼저 중심 페어 근처(거리 2)로 모은다.
  //    첫 인물이 PLAYER면 PLAYER가 제자리에 있고 상대가 다가오므로 정지하는 PLAYER를 중심으로 삼는다.
  const centerKey = pairSpecs[0]!.a.key === PLAYER && pairSpecs[0]!.b.key !== PLAYER ? pairSpecs[0]!.a.key : pairSpecs[0]!.b.key;
  const centerCell = sim.actors.get(centerKey)?.cell;
  const gatherBeats: Record<string, unknown>[] = [];
  const gatheredKeys = new Set<string>([pairSpecs[0]!.a.key, pairSpecs[0]!.b.key]);
  if (centerCell && pairSpecs.length > 1) {
    for (let pi = 1; pi < pairSpecs.length; pi += 1) {
      const pair = pairSpecs[pi]!;
      if (pair.overlap) continue;
      const anchor = pair.b;
      if (gatheredKeys.has(anchor.key)) continue;
      gatheredKeys.add(anchor.key);
      const cell = sim.actors.get(anchor.key)?.cell;
      if (cell && chebyshev(cell, centerCell) > 3) {
        sim.walk(anchor.key, centerCell, 2);
        gatherBeats.push({ kind: "approach", actor: idFor(anchor.key), target: idFor(centerKey), distance: 2, wait: true });
      }
    }
  }
  if (gatherBeats.length === 1) out.push(gatherBeats[0]!);
  else if (gatherBeats.length > 1) out.push({ kind: "parallel", beats: gatherBeats });

  // 2) 각 페어를 1칸(바로 옆)까지 접근시킨다.
  //    - Wave 1(겹치지 않는 페어들): 병렬 접근 (타깃이 모두 정지 상태라 런타임·시뮬레이션 일치)
  //    - Wave 2(홀수 꼬리 페어): Wave 1이 끝난 뒤 최종 위치로 접근 (타깃이 먼저 이동 완료)
  const reachablePairs: PairSpec[] = [];
  const runApproachWave = (wavePairs: readonly PairSpec[], allowPlayerMove: boolean): void => {
    const waveBeats: Record<string, unknown>[] = [];
    for (const p of wavePairs) {
      const cellA = sim.actors.get(p.a.key)?.cell;
      const cellB = sim.actors.get(p.b.key)?.cell;
      if (!cellA || !cellB) continue;
      if (chebyshev(cellA, cellB) <= 1) {
        reachablePairs.push(p);
        continue;
      }
      const mover = !allowPlayerMove && p.a.key === PLAYER && p.b.key !== PLAYER ? p.b : p.a;
      const target = mover === p.a ? p.b : p.a;
      const tCell = sim.actors.get(target.key)?.cell;
      if (!tCell) continue;
      const actor = sim.actors.get(mover.key);
      const before = actor ? { cell: actor.cell, dir: actor.dir } : undefined;
      const leg = sim.walk(mover.key, tCell, 1);
      const afterA = sim.actors.get(p.a.key)?.cell;
      const afterB = sim.actors.get(p.b.key)?.cell;
      const closed = leg.reached || (afterA && afterB && chebyshev(afterA, afterB) <= 1);
      if (!closed) {
        if (actor && before) { actor.cell = before.cell; actor.dir = before.dir; }
        warnings.push(`clash: '${p.a.name}' 와 '${p.b.name}' 사이 길이 막혀 가까이 붙지 못해 해당 충돌을 건너뛰었다.`);
        continue;
      }
      waveBeats.push({ kind: "approach", actor: idFor(mover.key), target: idFor(target.key), distance: 1, wait: true });
      reachablePairs.push(p);
    }
    if (waveBeats.length === 1) out.push(waveBeats[0]!);
    else if (waveBeats.length > 1) out.push({ kind: "parallel", beats: waveBeats });
  };

  runApproachWave(pairSpecs.filter((p) => !p.overlap), false);
  const overlapPairs = pairSpecs.filter((p) => p.overlap);
  if (overlapPairs.length > 0) runApproachWave(overlapPairs, true);

  if (reachablePairs.length === 0) return;

  // 3) 접근 후 실제 좌표로 페어별 충돌 방향(dir)을 계산해 한 번의 동시 clash 비트로 내보낸다.
  const compiledPairs = reachablePairs.map((p) => {
    const cellA = sim.actors.get(p.a.key)?.cell;
    const cellB = sim.actors.get(p.b.key)?.cell;
    return { a: idFor(p.a.key), b: idFor(p.b.key), dir: cellA && cellB ? dirTo(cellA, cellB) : ("right" as const) };
  });
  const primary = compiledPairs[0]!;
  const extraPairs = compiledPairs.slice(1, 4);
  const rounds = Math.max(1, Math.min(4, Math.round(b.rounds ?? (b.style === "cross" ? 1 : 2))));
  const style = b.style ?? (extraPairs.length > 0 ? "brawl" : "duel");
  const pace = b.pace;
  const mood = b.mood;
  const finisher = b.finisher ?? "none";
  out.push({
    kind: "clash",
    a: primary.a,
    b: primary.b,
    dir: primary.dir,
    ...(extraPairs.length > 0 ? { extraPairs } : {}),
    rounds,
    style,
    ...(pace ? { pace } : {}),
    ...(mood ? { mood } : {}),
    finisher,
  });
  const label = uniqueNames.map((n) => n.trim()).join("·");
  effects.push(`${label} clash simultaneously (${compiledPairs.length} pair${compiledPairs.length > 1 ? "s" : ""}, ${style}/${mood ?? "default"}/${pace ?? "default"}, ${rounds} rounds${finisher !== "none" ? `, finisher ${finisher}` : ""})`);
  sim.snapshot(`${label} 충돌`);
}
