import type { Project } from '@/project/types';
import { isEmeraldMonsterStyle } from '@/project/emeraldMonsterStyle';
import { collectorFieldMenu } from '@/project/fieldMenu';
import { resolveAssetResourceUrl } from '@/assets/generatedAssetResourceResolver';
import { isPassableLanding } from '@/project/collision';
import { checkMonsterCampaignDefinition } from '@/project/monsterCampaignConsistency';
import { LEGACY_CAMPAIGN_PLAN } from '@/project/examples/monsterExpedition/campaignPlan';
import mapTemplates from '@/project/examples/monsterExpedition/mapTemplates.json' with { type: 'json' };
import { maxTemplateOverlap, TEMPLATE_COPY_GATE, type OverlapGrid } from '@/project/mapTemplateOverlap';

/** 길·필드·던전 맵이 참고 견본을 칸 그대로 옮긴 것인가(겹침 ≥ TEMPLATE_COPY_GATE). 실내 표준 방·체육관·마을은 재지 않는다. */
export function monsterTemplateCopies(p: Project): { mapId: string; name: string; closest: string; overlap: number }[] {
  const templates = mapTemplates as unknown as Record<string, OverlapGrid>;
  const out: { mapId: string; name: string; closest: string; overlap: number }[] = [];
  for (const map of Object.values(p.maps)) {
    if (map.mapRole !== 'field' && map.mapRole !== 'dungeon') continue;
    const hit = maxTemplateOverlap({ width: map.width, height: map.height, lower: map.lowerTiles, tilesetId: map.tilesetId }, templates, { floor: TEMPLATE_COPY_GATE });
    if (hit && hit.overlap >= TEMPLATE_COPY_GATE) out.push({ mapId: map.id, name: map.name, closest: hit.key, overlap: Math.round(hit.overlap * 1000) / 10 });
  }
  return out;
}

/** 키 순서와 무관한 직렬화 — 보수가 맵 객체를 다시 짜며 lowerTiles 키를 뒤로 옮기기만 해도 지문이 바뀌어
 * 「마지막 변경 뒤 read_monster_game」 완료 검사가 끝나지 않았다(2026-10-07 사막 기획서 실편집기 녹화, 저장소에서 다시 읽은 문서). */
function canonical(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(v => v === undefined ? 'null' : canonical(v)).join(',')}]`;
  if (value && typeof value === 'object') return `{${Object.keys(value).filter(k => (value as Record<string, unknown>)[k] !== undefined).sort().map(k => `${JSON.stringify(k)}:${canonical((value as Record<string, unknown>)[k])}`).join(',')}}`;
  return JSON.stringify(value) ?? 'null';
}

export function monsterGameFingerprint(p: Project): string {
  // No image bytes in the receipt; refs identify durable bytes, inline data is hashed.
  let hash = 2166136261;
  const add = (text: string) => { for (let i=0;i<text.length;i++) hash=Math.imul(hash^text.charCodeAt(i),16777619); };
  add(canonical([p.meta,p.system,p.startMapId,p.startPos,p.maps,p.mapConnections,p.database,p.switches,p.variables]));
  for (const id of Object.keys(p.assets.uploaded).sort()) { add(id);add(canonical(p.assets.uploaded[id])); }
  return (hash>>>0).toString(16);
}

/** Actual complete authored inventory, never a model supplied success flag. */
export function reviewMonsterGame(p: Project) {
  const issues: string[] = [], campaign=p.system.monsterCampaign;
  // 검수 하한은 캠페인 정의(plan)가 정한다 — 체육관 3개·0개로 지은 캠페인이 72맵/8배지 상수에 막히지 않게. plan 이 없으면 옛 고정 계약.
  const plan=campaign?.plan??LEGACY_CAMPAIGN_PLAN;
  const maps=Object.values(p.maps), species=p.database.monsterSpecies??[];
  const roster=campaign?.speciesIds.map(id=>species.find(s=>s.id===id))??[];
  const allCommands: Record<string,unknown>[]=[];
  const walk=(value: unknown):void=>{if(Array.isArray(value)){value.forEach(walk);return;}if(!value||typeof value!=='object')return;const r=value as Record<string,unknown>;if(typeof r.kind==='string')allCommands.push(r);Object.values(r).forEach(walk);};
  for(const map of maps)for(const event of map.events)walk(event.pages??event.commands);
  const commands=(kind:string)=>allCommands.filter(c=>c.kind===kind);
  const known=(id:unknown)=>typeof id==='string'&&!!(p.assets.uploaded[id]?.ref||p.assets.uploaded[id]?.dataUrl||resolveAssetResourceUrl(id,{project:p}));
  const pr = p.system.playResolution;
  const cz = p.system.cameraZoom;
  const validEmeraldView =
    (pr?.width === 1280 && pr?.height === 720 && (cz === 4 || cz === 3))
    || (pr?.width === 480 && pr?.height === 320 && cz === 2);
  if (!validEmeraldView) issues.push('몬스터 수집 화면은 1280×720 HD · 카메라 4배(밀착 20×11.25칸) 또는 3배(표준 26.7×15칸)를 권장합니다.');
  if(!isEmeraldMonsterStyle(p))issues.push('에메랄드 참고 프로필이 적용되지 않았습니다.');
  if(isEmeraldMonsterStyle(p))for(const [id,asset] of Object.entries(p.assets.uploaded)) {
    if((id.startsWith('oprn_emerald_trainer_')||id==='oprn_emerald_professor')&&(asset.meta?.width!==64||asset.meta?.height!==64))issues.push(`에메랄드 인물 원본은64×64여야 합니다:${id}`);
    if(id.startsWith('oprn_emerald_field_cast_')&&(asset.meta?.width!==288||asset.meta?.height!==256||asset.meta?.frameWidth!==24||asset.meta?.frameHeight!==32))issues.push(`필드 캐스트는16×32 원본을 x4 여백에 담은288×256 컨테이너여야 합니다:${id}`);
  }
  if(!campaign)issues.push('실제 몬스터 캠페인 정의가 없습니다.');
  if(maps.length<plan.maps)issues.push(`전체 캠페인은 최소${plan.maps}맵이 필요합니다(현재${maps.length}).`);
  if(roster.length<plan.species||new Set(campaign?.speciesIds).size!==roster.length)issues.push(`도감에 고유${plan.species}종이 필요합니다(현재${roster.length}).`);
  const missing=roster.flatMap((s,i)=>!s?[campaign!.speciesIds[i]!]:!known(s.graphic.monsterResourceId)||!known(s.graphic.backResourceId)||!s.types?.length||!s.skillsByLevel?.length||!campaign?.speciesNotes[s.id]?[s.id]:[]);
  const skillIds=new Set(p.database.skills.map(s=>s.id));
  const speciesIds=new Set(species.map(s=>s.id));
  for(const s of roster)if(s){
    if((s.skillsByLevel??[]).some(move=>!skillIds.has(move.skillId)))issues.push(`기술 참조 오류:${s.id}`);
    if((s.evolutions??[]).some(e=>!speciesIds.has(e.toSpeciesId)))issues.push(`진화 참조 오류:${s.id}`);
    if(!Number.isFinite(s.captureRate)||s.captureRate<=0)issues.push(`포획률 누락:${s.id}`);
    for(const move of s.skillsByLevel??[]){const skill=p.database.skills.find(k=>k.id===move.skillId);if(skill&&(!skill.maxPp||skill.maxPp<1))issues.push(`기술PP 누락:${skill.id}`);}
  }
  if(missing.length)issues.push(`종별 정면/뒷면·타입·기술·생태 연결 누락: ${missing.join(', ')}`);
  if((campaign?.badges.length??0)<plan.gyms)issues.push(`체육관 배지${plan.gyms}개가 필요합니다(현재${campaign?.badges.length??0}개).`);
  const switchIds=new Set(p.switches.map(s=>s.id));
  for(const b of campaign?.badges??[])if(!p.maps[b.cityMapId]||!switchIds.has(b.switchId))issues.push(`배지 참조 오류:${b.id}`);
  for(const o of campaign?.objectives??[])if(!switchIds.has(o.switchId)||o.requiresSwitchId&&!switchIds.has(o.requiresSwitchId))issues.push(`목표 참조 오류:${o.id}`);
  if(!(campaign?.objectives.length))issues.push('스토리·리그·엔딩 진행 목표가 없습니다.');
  if(!(p.system.monsterCollection&&(p.system.battleParty==='monsters'||p.system.monsterBattleParty===true)&&p.system.battleModel==='gen1'))issues.push('포획·실제 몬스터 파티·gen1 규칙을 함께 설정하세요.');
  const menu=p.meta.oprnFieldMenu?.entries.map(e=>e.command)??[];
  if(collectorFieldMenu().entries.some(e=>!menu.includes(e.command)))issues.push('도감/동료/가방/수첩/지도/배지/저장/설정 메뉴 연결이 필요합니다.');
  if(p.meta.oprnShopPreset!=='collector'||p.system.dialogueStyle!=='handheld'||p.system.battleUiStyle!=='pokemon')issues.push('상점·대화·전투 표현이 에메랄드 프로필과 일치하지 않습니다.');
  if(!commands('giveMonster').length||!commands('choices').length)issues.push('실제 스타터 선택/지급 이벤트가 없습니다.');
  if(!commands('shop').length||!commands('recoverAll').length)issues.push('실제 상점과 회복 센터 이벤트가 필요합니다.');
  if(!commands('battleProcessing').length||!maps.some(m=>(m.encounterRate??0)>0&&!!(m.encounterTable?.length||m.troopIds?.length)))issues.push('트레이너 전투와 야생 조우가 필요합니다.');
  if(!commands('ending').length&&!commands('triggerEnding').length)issues.push('실제 엔딩 명령이 없습니다.');
  const transfers=commands('transfer');
  const graph=new Map<string,Set<string>>();
  for(const map of maps){const targets=new Set<string>();const visit=(v:unknown):void=>{if(Array.isArray(v)){v.forEach(visit);return;}if(!v||typeof v!=='object')return;const r=v as Record<string,unknown>;if(r.kind==='transfer'&&typeof r.mapId==='string')targets.add(r.mapId);Object.values(r).forEach(visit);};for(const e of map.events)visit(e.pages??e.commands);graph.set(map.id,targets);}
  const reached=new Set<string>([p.startMapId]);const queue=[p.startMapId];for(let i=0;i<queue.length;i++)for(const target of graph.get(queue[i]!)??[])if(!reached.has(target)){reached.add(target);queue.push(target);}
  const disconnected=maps.filter(m=>!reached.has(m.id)).map(m=>m.id);if(disconnected.length)issues.push(`시작부터 연결되지 않은 맵:${disconnected.join(', ')}`);
  for(const c of transfers)if(typeof c.mapId!=='string'||!p.maps[c.mapId])issues.push(`출입구 대상 맵이 없습니다:${String(c.mapId)}`);
  if(transfers.length<plan.links)issues.push(`전체 맵 연결이 부족합니다(현재${transfers.length}, 기준${plan.links}방향).`);
  const start=p.maps[p.startMapId];if(!start||!isPassableLanding(p,start,p.startPos.x,p.startPos.y))issues.push('저작 시작 위치가 통행 가능한 실제 맵 칸이 아닙니다.');
  const opening=p.system.opening;if(!opening?.enabled||!opening.scenes.length)issues.push('교수·몬스터 소개와 플레이 진입 오프닝이 필요합니다.');
  if(opening?.scenes.some(scene=>scene.kind==='video'))issues.push('에메랄드 소개는 동영상이 아니라 Enter로 넘길 수 있는 장면이어야 합니다. 기존 오프닝 교체가 요청된 경우 replaceOpening:true로 보수하세요.');
  // 예전 정지 초상 소개(책)는 Enter 확인 페이지와 실제 교수 초상이 필요하다. 지금 생성기는 레이어 애니메틱 컷을 쓴다.
  const book=p.meta.oprnOpeningBook;
  if(book&&opening?.scenes.some(scene=>scene.durationMs!==0))issues.push('교수 초상 소개는 Enter 확인 페이지로 이어져야 합니다. 기존 오프닝 교체가 요청된 경우 replaceOpening:true로 보수하세요.');
  if(book&&(!book.portraitResourceId||!known(book.portraitResourceId)))issues.push('실제 교수 초상 그림이 소개에 연결되지 않았습니다.');
  for(const scene of opening?.scenes??[]){
    if(scene.kind==='image'&&!known(scene.resourceId))issues.push(`오프닝 실제 그림이 없습니다:${scene.id}`);
    if(scene.kind==='animatic')for(const layer of scene.composition.layers)if(layer.kind==='image'&&!known(layer.resourceId))issues.push(`오프닝 장면 그림이 없습니다:${scene.id}/${layer.id}`);
  }
  if(!opening?.musicResourceId||!known(opening.musicResourceId))issues.push('실제 오프닝 음악이 연결되지 않았습니다.');
  for(const finding of checkMonsterCampaignDefinition(p))if(finding.severity==='blocker')issues.push(finding.message);
  const templateCopies=monsterTemplateCopies(p);
  const warnings=templateCopies.map(c=>`${c.name}(${c.mapId})이 참고 견본 ${c.closest} 와 ${c.overlap}% 같습니다 — build_monster_game create 를 다른 mapSeed 로 다시 짓거나 그 맵을 직접 고쳐 배치를 바꾸세요.`);
  return {reference:p.meta.oprnMonsterStyle??null,templateCopies,warnings,resolution:p.system.playResolution??null,cameraZoom:p.system.cameraZoom??1,campaignId:campaign?.id??null,plan:{gyms:plan.gyms,species:plan.species,maps:plan.maps,links:plan.links,declared:!!campaign?.plan},maps:maps.length,species:roster.length,badges:campaign?.badges.length??0,objectives:campaign?.objectives.length??0,transfers:transfers.length,trainerBattles:commands('battleProcessing').length,shops:commands('shop').length,missingSpecies:missing,start:{mapId:p.startMapId,...p.startPos},issues,verificationScope:'authored structure/resources only',playbackVerified:false as const};
}
