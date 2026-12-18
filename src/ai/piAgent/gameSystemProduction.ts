import type { Project } from '../../project/types';
import type { ToolResult } from '../../editor/tools/types';
const GAME_SYSTEM_TOOL_NAMES = [
  "read_game_systems", "review_game_systems", "configure_monster_style", "build_monster_game",
  "configure_field_menu", "set_dialogue_system", "set_vn_extras", "set_vn_look",
  "configure_shop_presentation", "set_sell_prices", "configure_monster_campaign",
  "configure_monster_system", "compose_music", "set_game_audio",
] as const;

/** 자연어 4개국어 정규식 추측을 제거하고 명시적 게임 시스템 도구 이름만 판정한다. */
export const GAME_SYSTEM_REQUEST_PATTERN = {
  test: (text: string): boolean => GAME_SYSTEM_TOOL_NAMES.some((tool) => text.includes(tool)),
} as const;

/** Completion evidence from actual tools, independent of the assistant's final text. */
export class PiGameSystemProduction {
  /** enabled=false: 조수 v2 — read/review_game_systems 를 싣지 않으므로 이 검사를 채울 길이 없다(2026-10-25 실조수: 스토어 음악을 다 건 뒤에도 「미완료」로 끝났다). */
  constructor(private readonly enabled = true) {}
  requested = false;
  private read = false;
  private reviewed = '';
  private reviewIssues: string[] = [];
  record(name:string,result:ToolResult,p:Project):void {
    if(!this.enabled||!result.ok)return;
    if(name==='read_game_systems')this.read=true;
    if(['configure_monster_style','build_monster_game','configure_field_menu','set_dialogue_system','set_vn_extras','set_vn_look','configure_shop_presentation','set_sell_prices','configure_monster_campaign','configure_monster_system','compose_music','set_game_audio'].includes(name))this.requested=true;
    if(name==='review_game_systems'){
      this.reviewed=this.fingerprint(p);
      const issues=(result.data as {issues?:unknown})?.issues;
      this.reviewIssues=Array.isArray(issues)?issues.filter((x):x is string=>typeof x==='string'):[];
    }
  }
  private fingerprint(p:Project):string {
    const s=p.system;
    return JSON.stringify([p.meta.oprnMonsterStyle,s.playResolution,s.cameraZoom,s.battleParty,s.monsterBattleParty,s.monsterCollection,s.battleModel,s.battleUiStyle,s.menuUiStyle,s.fieldHud,p.meta.oprnFieldMenu,p.meta.oprnDialogueSystem,p.meta.oprnVnExtras,p.meta.oprnShopPreset,s.sellPrices,s.monsterCampaign,
      s.titleScreen?.musicResourceId,s.opening?.musicResourceId,s.defaultBgmResourceId,s.battleBgmResourceId,s.battleVictoryMeResourceId,s.battleDefeatSeResourceId,p.meta.oprnMenuSounds,
      Object.entries(p.meta.oprnMusicScores??{}).map(([id,v])=>[id,v.sha256,p.assets.uploaded[id]?.ref??p.assets.uploaded[id]?.dataUrl]),Object.entries(p.maps).map(([id,m])=>[id,m.bgm])]);
  }
  inspect(p:Project):string[]{
    if(!this.requested)return [];
    return [...(!this.read?['read_game_systems로 실제 설정을 먼저 확인하세요.']:[]),
      ...(this.reviewed!==this.fingerprint(p)?['마지막 시스템/음악 설정 뒤 review_game_systems로 실제 조합을 다시 검토하세요.']:this.reviewIssues)];
  }
}
