// 조수 v2 그림 검사 — 확대 배율·현대 맵의 기본 판타지 주인공 등 구조적 데이터 불일치만 점검한다.
// 자연어 이름/설명 기반 외형·시대 추측은 제거하고 시각 검수(VQA)와 구조화 메타데이터에 위임한다.
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { CHARSET_FRAME_WIDTH } from "@/assets/easyrpgRtp";
import { normalizeCharacterScale } from "@/project/footprint";
import type { EventPageGraphic, Project } from "@/project/types";
import { tagged, type Finding } from "./finding";

type Obj = Record<string, unknown>;

/** 걷기 칩 한 칸의 가로 화소. 번들 칩은 24, 업로드 칩은 meta.frameWidth. 칩이 아닌 그림(전투 그림에서 만든 필드 적)은 undefined. */
function frameWidthOf(project: Project, spriteId: string | undefined): number | undefined {
  if (!spriteId) return undefined;
  const uploaded = project.assets.uploaded?.[spriteId];
  if (uploaded) return uploaded.kind === "charset" ? uploaded.meta?.frameWidth ?? CHARSET_FRAME_WIDTH : undefined;
  return findCharsetAsset(spriteId) ? CHARSET_FRAME_WIDTH : undefined;
}

/**
 * 칩 한 칸이 화면에 그려지는 가로 화소(파티와 같은 맵 기준). 16px 칸에서 24px 칩의 자동 맞춤은 1배라 파티도 1배다 —
 * 자동(auto)이면 scale 은 그 위에 곱하는 몸 배율, 수동이면 절대 배율이라 둘 다 칸 폭 × scale 이다.
 */
function drawnWidth(frameWidth: number, graphic: Pick<EventPageGraphic, "scale"> | undefined): number {
  return frameWidth * normalizeCharacterScale(graphic?.scale);
}

/**
 * 파티보다 훨씬 크게 그려지는 칩(J23). 보스가 아닌 이벤트가 파티 칩의 1.75배 이상이면 짚는다 — 확대한 24px 칩은 도트가 뭉툭해
 * 같은 화면의 파티와 다른 해상도로 보인다. 이번에 새로 만들거나 바꾼 이벤트만 본다.
 */
export function oversizedSprites(before: Project, after: Project): Finding[] {
  const hero = after.database.actors.find((a) => a.id === (after.system.startActorIds?.[0] ?? "actor_hero")) ?? after.database.actors[0];
  const partyWidth = frameWidthOf(after, hero?.characterResourceId) ?? CHARSET_FRAME_WIDTH;
  const old = new Map<string, string>();
  for (const map of Object.values(before.maps)) for (const ev of map.events ?? []) old.set(`${map.id}/${ev.id}`, JSON.stringify(ev.pages ?? []));
  const out: Finding[] = [];
  for (const map of Object.values(after.maps)) {
    for (const ev of map.events ?? []) {
      if (old.get(`${map.id}/${ev.id}`) === JSON.stringify(ev.pages ?? [])) continue;
      const evMeta = ev as unknown as Obj;
      if (evMeta.isBoss === true || evMeta.role === "boss" || ev.id.endsWith("_boss")) continue;
      for (const [pageIndex, page] of (ev.pages ?? []).entries()) {
        const graphic = page.graphic;
        const width = frameWidthOf(after, graphic?.sprite?.id);
        if (!graphic || !width) continue;
        const ratio = drawnWidth(width, graphic) / partyWidth;
        if (ratio < 1.75) continue;
        const scaleText = (graphic as Obj).scale !== undefined ? `배율 ${String((graphic as Obj).scale)}` : `칸 ${width}px`;
        out.push(tagged("game", "크기", `「${ev.name || ev.id}」(${map.name ?? map.id}, ${ev.id}) ${pageIndex + 1}쪽 그림이 파티 칩의 ${ratio.toFixed(1)}배로 그려진다(${scaleText}) — 확대한 칩은 도트가 뭉툭해 16px 파티 옆에서 다른 해상도로 보인다. 보스가 아니면 patch_event_page 로 graphic.scale 을 빼서(또는 1) 파티와 같은 크기로 두고, 큰 몸이 필요하면 큰 그림(3×2 몸)이 있는 보스 그림을 고른다.`, { target: { mapId: map.id, eventId: ev.id } }));
        break;
      }
    }
  }
  return out;
}

/** 이름·외형 설명 자연어 정규식 휴리스틱을 제거했다(시각 불일치는 VQA 가 직접 판정). */
export function lookMismatches(_before: Project, _after: Project): Finding[] {
  return [];
}

/** 요청·제목의 시대 키워드 정규식 추측을 제거했다(타이틀 화풍·시대 적합성은 VQA 가 직접 판정). */
export function titleBackdropMismatch(_project: Project, _task: string): Finding[] {
  return [];
}

// ───────────────────────── 주인공 모습 ↔ 장르 ─────────────────────────

/**
 * 현대 칩셋 맵이 있는 게임에 주인공이 공장 기본 판타지 검사(Actor1 0번 — 두건·망토·검·방패)로 남았다(J43).
 * 맵 칩셋(데이터)만 본다.
 */
export function pristineFantasyHero(project: Project): Finding[] {
  const hero = project.database.actors.find((a) => a.id === "actor_hero") ?? project.database.actors[0];
  if (!hero || (hero.characterResourceId !== undefined && hero.characterResourceId !== "easyrpg-charset-actor1") || (hero.characterIndex ?? 0) !== 0) return [];
  const modernMaps = Object.values(project.maps).filter((map) => {
    const tileset = project.tilesets[map.tilesetId ?? ""] as ({ family?: string; era?: string } | undefined);
    const fam = (tileset?.family ?? "").toLowerCase();
    const isModernFamily = tileset?.era === "modern" || fam.includes("modern") || fam.includes("jp") || fam.includes("kr-") || fam.includes("city");
    const tid = map.tilesetId ?? "";
    return isModernFamily || tid.startsWith("jp_city") || tid.startsWith("modern") || tid.startsWith("kr_");
  });
  if (!modernMaps.length) return [];
  const where = `현대 맵 ${modernMaps.slice(0, 2).map((m) => m.name).join("·")}`;
  return [tagged("game", "주인공", `주인공(${hero.name}, ${hero.id})이 편집기 기본 판타지 검사 칩(easyrpg-charset-actor1 0번: 두건·망토, 검·방패 장비)이다 — ${where}에 맞지 않는다. list_npc_graphics{query:<주인공의 나이·성별·차림 낱말>} 의 appearance 를 읽고 맞는 칸으로 upsert_actor{id:'${hero.id}', characterResourceId, characterIndex, faceResourceId(그 칸의 face, 없으면 비움)} 하고, 전투가 없으면 initialEquipment 의 weapon·shield 를 비운다.`)];
}
