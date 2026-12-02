// src/editor/walkChipGeneration.ts
/**
 * 조수 도구 generate_walk_chip 의 편집기 쪽 — 외형 연결(쓰기 도구)이 끝난 뒤 공방 작업 줄에 char-gen 「글로」 작업을 세운다.
 * 작업 줄이 호스트 상태를 읽고, 다 그리면 묶음을 넣고(afterPackInstalled) 그 외형의 걷기 칩을 새 칩으로 바꾼다.
 * 조수는 기다리지 않는다 — 생성은 수 분 걸리고, 그동안 외형에는 임시 칩이 서 있다.
 * 두 길: 브라우저 세션(assistantSession 분기 → startWalkChipFromAssistant) · Pi 워커(render_request → startWalkChipJob).
 */
import type { ToolResult } from "@/editor/tools/types";
import type { CharacterAppearanceRecord } from "@/project/types";
import { store } from "@/project/store";
import { genId } from "@/util/id";

/** 첫 화면에서 올린 주인공 사진으로 배우 1 외형을 연결하고 공방 char-gen(mode: "photo") 작업을 시작한다. */
export async function startHeroPhotoWalkChipJob(input: { readonly photo: string; readonly name?: string }): Promise<string> {
  const label = input.name?.trim() || "주인공";
  let appearanceId = store.getCurrent().database.actors[0]?.appearanceId;
  if (!appearanceId || !store.getCurrent().database.characterAppearances?.some((r) => r.id === appearanceId)) {
    const record: CharacterAppearanceRecord = { id: genId("appearance"), name: label, description: `${label} (사진 기반 도트 주인공)` };
    appearanceId = record.id;
    store.update((draft) => {
      (draft.database.characterAppearances ??= []).push(record);
      const hero = draft.database.actors[0];
      if (hero) hero.appearanceId = record.id;
    }, { scope: "project", label: "사진 기반 주인공 외형 등록", origin: "system" });
  }
  const { workshopQueue } = await import("@/editor/workshop/queue/workshopQueue");
  const queue = workshopQueue();
  const job = await queue.enqueueRemote({
    kind: "char-gen",
    mode: "photo",
    photo: input.photo,
    text: label,
    appearanceId,
    title: label,
  });
  if (job.error) {
    await queue.remove(job.id).catch(() => undefined);
    throw new Error(job.error);
  }
  return job.id;
}

/** 작업 줄에 세운다 -> 작업 id. 호스트에 보내지 못하면 실패한 좀비 작업을 정리하고 그 이유로 던진다. */
export async function startWalkChipJob(input: { readonly appearanceId: string; readonly description: string; readonly name?: string }): Promise<string> {
  const name = input.name || store.getCurrent().database.characterAppearances?.find((record) => record.id === input.appearanceId)?.name || input.description.slice(0, 24);
  const { workshopQueue } = await import("@/editor/workshop/queue/workshopQueue");
  const queue = workshopQueue();
  const job = await queue.enqueueRemote({ kind: "char-gen", mode: "text", text: input.description, appearanceId: input.appearanceId, title: name, source: "assistant" });
  if (job.error) {
    await queue.remove(job.id).catch(() => undefined);
    throw new Error(job.error);
  }
  return job.id;
}

export async function startWalkChipFromAssistant(linked: ToolResult): Promise<ToolResult> {
  const data = linked.data as { appearanceId?: string; description?: string } | undefined;
  const appearanceId = data?.appearanceId;
  const description = data?.description;
  if (!linked.ok || !appearanceId || !description) return linked;
  try {
    const jobId = await startWalkChipJob({ appearanceId, description });
    return {
      ...linked,
      summary: `${linked.summary} 공방 작업 줄에서 걷기 칩을 만드는 중이다(보통 5~12분). 다 되면 외형의 칩이 저절로 바뀌고 이은 배우·이벤트도 함께 바뀐다 — 기다리지 말고 다음 작업을 계속한다.`,
      data: { ...data, status: "generating", jobId },
    };
  } catch (error) {
    const reason = error instanceof Error ? error.message : String(error);
    return {
      ok: false,
      summary: `걷기 칩 생성을 시작하지 못해(${reason}) 외형 연결을 되돌리고 원래 칩·짝 얼굴을 유지했습니다 — 사용자에게 알리고 다음 작업을 계속한다.`,
      issues: [{ severity: "error", code: "walk-chip-not-started", message: reason }],
      warnings: [...(linked.warnings ?? []), `walk-chip-not-started: ${reason}`],
      data: { status: "failed", error: reason },
    };
  }
}
