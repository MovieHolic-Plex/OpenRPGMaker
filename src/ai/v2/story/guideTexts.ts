// 안내 글이 실제 자리와 맞는가 — 목표 줄의 보이지 않는 대상에 기댈 곳을 붙이고, 사람 대사의 「누가 어디에서」를 실제 자리로 고친다(끝맺음 lanes, 맵마다).
//
// 왜(2026-10-30 회귀 ebfe-sl):
//  - sl1 terra jrpg: 목표 「마왕에게 맞설 보급품을 챙긴다 (용사의 보급품)」 — 「용사의 보급품」은 회복의 샘 남서쪽 (8,6)의 그림 없는 조사 칸이었다.
//    같은 맵 대상은 이름만 적는 규칙(whereHint)이라 어디인지가 없었고, 판정자는 마을을 다 돌고도 못 찾았다(«얻는 곳 안내 없음»).
//  - sl3 opus jrpg: 대장장이 대사 「촌장님이 광장에서 널 찾던데」 — 촌장은 광장이 아니라 대장간 남쪽 (19,29)에 서 있었다. 판정자는 광장들을 돌았다.
// 규칙:
//  1) 목표 줄(objectiveChip) 글 끝의 「(이름)」이 그 목표를 거는 맵의 이벤트 이름이고 그 이벤트에 보이는 그림이 없으면
//     「(이름: 기댈 곳)」으로 바꾼다(landmarkWord — 회복의 샘·상인·그림 있는 이름 이벤트·처음 선 자리, 6칸 안).
//     꼬리 없이 글이 그 이름을 부르면(«○○를 살펴보자») 글 끝에 「(기댈 곳)」을 붙인다.
//  2) 대사 글의 「<사람>(님)이 <곳>에서/에」에서 <사람>이 같은 맵 이벤트 이름이고 <곳> 낱말이 그 사람 둘레(3칸) 칸 이름표·이벤트 이름에 없으면,
//     <곳>을 말하는 이(그 대사 이벤트)에서 본 방위(「바로 남쪽」 「동쪽」)로 바꾼다. 말하는 이가 그 사람 자신이면 두지 않는다.
// 고친 것만 적는다. 새 그림은 없다.
import { landmarkWord } from "../judge/objectiveWhere";
import { isObjectiveCommand } from "../judge/objectiveCommand";
import type { GameEvent, Project } from "@/project/types";
import type { BuildRun } from "../shared/types";
import { cloneProjectSharingSharedDictionaries } from "@/project/projectClone";

type Obj = Record<string, unknown>;

/** 보이는 그림이 있는 이벤트인가(첫 그림 있는 페이지 기준 — 투명·그림 없음이면 아니다). */
function visible(ev: GameEvent): boolean {
  return (ev.pages ?? []).some((p) => {
    const g = (p.graphic ?? {}) as { transparent?: boolean; sprite?: unknown; appearanceId?: unknown; tileId?: unknown };
    return g.transparent !== true && !!(g.sprite || g.appearanceId || typeof g.tileId === "number");
  });
}

function eachCommand(node: unknown, fn: (c: Obj) => void): void {
  if (Array.isArray(node)) { for (const n of node) eachCommand(n, fn); return; }
  if (!node || typeof node !== "object") return;
  const r = node as Obj;
  if (typeof r.kind === "string") fn(r);
  for (const v of Object.values(r)) if (v && typeof v === "object") eachCommand(v, fn);
}

/** 이 맵 이벤트의 목표 줄을 실제 자리에 맞춘다(대사 원문은 건드리지 않는다). project 를 그 자리에서 고친다. 한 일 글. */
function fixGuideTexts(project: Project, mapId: string): string[] {
  const map = project.maps[mapId];
  if (!map) return [];
  const notes: string[] = [];
  const byName = new Map<string, GameEvent>();
  for (const e of map.events ?? []) { const n = String(e.name ?? "").trim(); if (n.length >= 2 && !byName.has(n)) byName.set(n, e); }
  for (const ev of map.events ?? []) eachCommand(ev.pages ?? [], (c) => {
    // 1) 목표 줄의 「(이름)」
    if (!isObjectiveCommand(c as never)) return;
    const fields = c.fields as Obj;
    const message = String(fields.message);
    const trimmed = message.trimEnd();
    const open = trimmed.endsWith(")") ? trimmed.lastIndexOf("(") : -1;
    const inner = open >= 0 ? trimmed.slice(open + 1, -1) : "";
    const hasParen = open >= 0 && inner.length >= 2 && inner.length <= 30 && !inner.includes("(") && !inner.includes(")") && !inner.includes(":");
    const named = hasParen ? inner.trim() : message.includes("(") ? undefined : [...byName.keys()].filter((n) => message.includes(n)).sort((x, y) => y.length - x.length)[0];
    const target = named ? byName.get(named) : undefined;
    if (named && target && (hasParen || target.id !== ev.id) && !visible(target)) {
      const where = landmarkWord(project, map, target.x, target.y, target.id);
      if (where) {
        fields.message = hasParen ? `${trimmed.slice(0, open)}(${named}: ${where})` : `${message} (${where})`;
        notes.push(`목표 「${message.slice(0, 30)}…」 대상 「${named}」은 그림이 없다 → 「${where}」를 붙임`);
      }
    }
  });
  return notes;
}

/** 끝맺음 lanes 용: 사본에서 고쳐 바뀌었으면 바꿔 넣는다. */
export function checkGuideTexts(run: BuildRun, mapId: string): string[] {
  // 타일셋·업로드 자산은 원본을 가리키는 사본(projectClone.ts) — 여기서는 맵의 이벤트만 고친다. 통째 structuredClone 은 맵 한 장에 1.3~1.9초였고
  // 맵마다 세 단계가 불러 출구 마감이 30초 넘게 워커 루프를 막았다(2026-11-12 CPU 프로파일: 마감 48초 중 47초가 이 세 사본).
  const next = cloneProjectSharingSharedDictionaries(run.ctx.project);
  const notes = fixGuideTexts(next, mapId);
  if (notes.length) run.ctx.project = next;
  return notes;
}
