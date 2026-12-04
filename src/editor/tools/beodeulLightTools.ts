import architecture from '@/assets/beodeulArchitectureCatalog.json' with { type: "json" };
import catalog from '@/assets/beodeulGroundCatalog.json' with { type: "json" };
import { createBeodeulGroundTileset, ensureBeodeulGroundReferences } from '@/project/defaults/beodeulGround';
import { translateTiles } from '@/project/objectStamp';
import { houseSetBaseTiles } from '@/project/houseSetKit';
import { layerTileAt, setLayerTileAt } from '@/project/mapLayers';
import { flatHillStats } from '@/editor/flatGridTerrain';
import type { Project, StructureKitDef } from '@/project/types';
import { activeToolLockRegion, ToolError, type ToolDefinition } from './types';

type LightingRecipe=(typeof catalog.recipes)[number]&{lighting?:boolean;anchor?:string;dx?:number;dy?:number;baseTile?:number;variant?:number};
const recipes=catalog.recipes as LightingRecipe[];
type Anchor={kit:StructureKitDef;x:number;y:number};
type AreaRect={readonly x:number;readonly y:number;readonly w:number;readonly h:number};

/** Ground-only daylight. Each original building pixel, object position and entrance stays intact. */
export function harmonizeBeodeulDaylight(project:Project,mapId:string,options:{shadows?:boolean;roads?:boolean;meadow?:boolean;area?:AreaRect}={}){
  const map=project.maps[mapId],target=map&&project.tilesets[map.tilesetId];
  if(!map||target?.image.id!=='tex_beodeul_city'||target.tileSize!==16)throw new ToolError('버들항 16px 맵이 필요합니다.');
  const lock=activeToolLockRegion(project);
  const lockRect=lock&&lock.mapId===map.id?{x:lock.x,y:lock.y,w:lock.width,h:lock.height}:undefined;
  let clip:AreaRect|undefined=options.area??lockRect;
  if(clip&&lockRect){
    const x0=Math.max(clip.x,lockRect.x),y0=Math.max(clip.y,lockRect.y);
    const x1=Math.min(clip.x+clip.w,lockRect.x+lockRect.w),y1=Math.min(clip.y+clip.h,lockRect.y+lockRect.h);
    if(x1<=x0||y1<=y0)throw new ToolError(`area 가 선택 잠금 영역 (${lockRect.x},${lockRect.y}) ${lockRect.w}×${lockRect.h} 밖입니다.`,{code:'out-of-lock-region',mapId});
    clip={x:x0,y:y0,w:x1-x0,h:y1-y0};
  }
  const inClip=(tx:number,ty:number):boolean=>!clip||(tx>=clip.x&&ty>=clip.y&&tx<clip.x+clip.w&&ty<clip.y+clip.h);
  const light=recipes.filter(r=>r.lighting),source=project.tilesets.beodeul_ground??=createBeodeulGroundTileset();
  ensureBeodeulGroundReferences(source);
  const translated=translateTiles(source,target,light.flatMap(r=>r.rows.flat()));
  const grafts=new Map(target.tileGrafts?.map(g=>[g.targetTile,g]));
  const sourceRecipe=new Map(light.flatMap(r=>r.rows.flat().filter(n=>n>=0).map(n=>[n,r] as const)));
  const own=(n:number)=>{const g=grafts.get(n);return g?.sourceChipset==='tex_beodeul_ground'?sourceRecipe.get(g.sourceTile):undefined;};
  const base=(n:number)=>{const g=grafts.get(n);return own(n)?.baseTile??(g?.sourceChipset==='tex_beodeul_city'?g.sourceTile:n);};
  const wanted={shadows:options.shadows!==false,roads:options.roads!==false,meadow:options.meadow!==false};
  // A repeated complete application is a no-op, including its tileset metadata.
  const already=Array.from({length:map.width*map.height},(_,i)=>inClip(i%map.width,Math.floor(i/map.width))&&Boolean(own(layerTileAt(map,2,i))?.anchor)).some(Boolean);
  if(already&&wanted.shadows&&wanted.roads&&wanted.meadow)return{summary:'이 맵에는 공용 일광·접지 보정이 이미 있습니다.',data:{mapId,alreadyApplied:true,changes:0}};
  // 집 벌(게임마다 다른 집 그림) 칸은 원본 킷의 같은 자리 칸으로 읽는다 — 벌 집도 같은 집으로 알아보고 같은 그림자를 받는다(project/houseSetKit.ts).
  const setBase=houseSetBaseTiles(target);
  const native=(n0:number)=>{const n=setBase.get(n0)??n0,g=grafts.get(n);return g?.sourceChipset==='tex_beodeul_city'?g.sourceTile:g?.sourceChipset==='tex_beodeul_door'?(g.sourceTile<8?5743:2333):n;};
  const kitIds=new Set([...architecture.buildings.flatMap(b=>[b.id,b.sourceKit]),'bd-tree-03a8f7','bd-tree-3e8732','bd-tree-1a786c']);
  const anchors:Anchor[]=[];
  for(const kit of target.structureKits??[]){
    if(!kitIds.has(kit.id))continue;
    const first=kit.rows.flatMap((r,y)=>(r.upperTiles ?? []).map((n,x)=>({n,x,y}))).find(p=>p.n>=0);if(!first)continue;
    for(let i=0;i<map.width*map.height;i++){
      if(native(layerTileAt(map,3,i))!==first.n)continue;
      const x=i%map.width-first.x,y=Math.floor(i/map.width)-first.y;
      if(x<0||y<0||x+kit.width>map.width||y+kit.height>map.height)continue;
      if(kit.rows.every((r,dy)=>(r.upperTiles ?? []).every((n,dx)=>n<0||native(layerTileAt(map,3,(y+dy)*map.width+x+dx))===n)))anchors.push({kit,x,y});
    }
  }
  const unique=anchors.filter((a,ai)=>!anchors.some((b,bi)=>bi!==ai&&b.x<=a.x&&b.y<=a.y&&b.x+b.kit.width>=a.x+a.kit.width&&b.y+b.kit.height>=a.y+a.kit.height&&(b.kit.width*b.kit.height>a.kit.width*a.kit.height||b.kit.width*b.kit.height===a.kit.width*a.kit.height&&bi<ai)));
  const flatLevels = !map.relief?.levels ? flatHillStats(map, target)?.levels : undefined;
  const levels = map.relief?.levels ?? flatLevels;
  const ramps = map.relief?.ramps;
  const placements:Array<{recipe:string;x:number;y:number;cells:number}>=[];let roadCells=0,shadowCells=0,meadowCells=0;
  const stamp=(r:LightingRecipe,x:number,y:number,grassOnly=false,footLv?:number)=>{
    let cells=0;
    for(let dy=0;dy<r.height;dy++)for(let dx=0;dx<r.width;dx++){
      const n=r.rows[dy]?.[dx]??-1,tx=x+dx,ty=y+dy,i=ty*map.width+tx;
      if(n<0||tx<0||ty<0||tx>=map.width||ty>=map.height||!inClip(tx,ty))continue;
      if(ramps?.[i])continue;
      if(levels){
        const cellLv=levels[i]??0;
        if(footLv!==undefined ? cellLv!==footLv : cellLv!==0)continue;
      }
      // Preserve authored leaves, soil, root shadows and all other existing layer-2 art.
      const baseTile=base(layerTileAt(map,1,i));
      if(layerTileAt(map,2,i)>=0||(grassOnly&&baseTile!==737&&baseTile!==7528&&baseTile!==4618))continue;
      setLayerTileAt(map,2,i,translated.map.get(n)!);cells++;
    }
    if(cells)placements.push({recipe:r.id,x,y,cells});return cells;
  };
  if(wanted.shadows)for(const a of unique){
    const id=a.kit.id.startsWith('bd-tree-')?a.kit.id:architecture.buildings.find(b=>b.id===a.kit.id||b.sourceKit===a.kit.id)?.id;
    const r=light.find(r=>r.anchor===id);
    const fx=Math.max(0,Math.min(map.width-1,a.x+Math.floor(a.kit.width/2))),fy=Math.max(0,Math.min(map.height-1,a.y+a.kit.height-1));
    const footLv=levels?(levels[fy*map.width+fx]??0):0;
    if(r)shadowCells+=stamp(r,a.x+(r.dx??0),a.y+(r.dy??0),false,footLv);
  }
  if(wanted.roads){
    const newRoads:number[]=[];
    for(let i=0;i<map.width*map.height;i++){
      if(!inClip(i%map.width,Math.floor(i/map.width))||ramps?.[i])continue;
      const n=base(layerTileAt(map,1,i)),r=light.find(r=>r.baseTile===n&&r.variant===((i%map.width+Math.floor(i/map.width)*3)%2));
      if(!r)continue;
      const tile=translated.map.get(r.rows[0]![0]!)!;
      if(layerTileAt(map,1,i)!==tile){setLayerTileAt(map,1,i,tile);roadCells++;}
      newRoads.push(tile);
    }
    const group=target.autotileGroups?.find(g=>g.id==='beodeul_road_autotile');
    if(group)group.connectTileIds=[...new Set([...(group.connectTileIds??[]),...newRoads])];
  }
  if(wanted.meadow){
    const occupiedCenters:Array<{x:number;y:number}>=[];
    // Larger subtle patches follow existing houses/trees (including hilltop plateaus); do not scatter extra props or move objects.
    for(const [ai,a] of unique.entries())for(const [dx,dy] of [[-3,a.kit.height-1],[a.kit.width-1,a.kit.height]] as const){
      const x=a.x+dx,y=a.y+dy;
      if(occupiedCenters.some(p=>Math.abs(p.x-x)<4&&Math.abs(p.y-y)<3))continue;
      const fx=Math.max(0,Math.min(map.width-1,a.x+Math.floor(a.kit.width/2))),fy=Math.max(0,Math.min(map.height-1,a.y+a.kit.height-1));
      const footLv=levels?(levels[fy*map.width+fx]??0):0;
      const r=light.find(r=>r.id===`bdg-light-meadow-${ai%3}`)!;
      const cells=stamp(r,x,y,true,footLv);meadowCells+=cells;if(cells)occupiedCenters.push({x,y});
    }
  }
  return{summary:`원본 집·나무를 보존하며 공용 일광 그림자 ${unique.length}곳, 길 경계 ${roadCells}칸, 은은한 잔디 변화 ${meadowCells}칸을 보정했습니다.`,data:{mapId,sun:'upper-left',shadowCells,roadCells,meadowCells,anchors:unique.map(a=>({kit:a.kit.id,x:a.x,y:a.y})),placements,originalUpperPreserved:true,originalObjectsAndEventsPreserved:true}};
}

export const BEODEUL_LIGHT_TOOLS:readonly ToolDefinition[]=[{
  name:'harmonize_beodeul_daylight',mode:'write',domains:['tile','map'],preservesAuthoredRaster:true,
  description:'버들항 기존 맵의 집·지붕·나무·소품·길 연결·출입을 유지하고 같은 방향(왼쪽 위)의 짧은 땅 그림자·짙은 접촉 그림자를 적용한다. 원본 포석의 밝은 연석만 낮추고 집/나무 곁에 낮은 대비의 큰 잔디/흙 변화를 더한다. 새 맵 생성·물체 이동·전역 어둡게 하기 없음. 공용 자료 beodeul-ground-dressing의 일광 보정 문서와 이미지를 먼저 읽는다. 기존 2층 그림/높이는 보존하며 반복 호출은 중복하지 않는다.',
  parameters:{type:'object',properties:{mapId:{type:'string'},area:{type:'object',properties:{x:{type:'integer'},y:{type:'integer'},w:{type:'integer'},h:{type:'integer'}},required:['x','y','w','h'],description:'보정할 사각형 영역(생략 시 선택 영역 또는 맵 전체)'}},required:['mapId'],additionalProperties:false},
  run:(project,args)=>{
    const raw=args.area as Record<string,unknown>|undefined;
    const area=raw?{x:Math.floor(Number(raw.x)),y:Math.floor(Number(raw.y)),w:Math.floor(Number(raw.w)),h:Math.floor(Number(raw.h))}:undefined;
    return harmonizeBeodeulDaylight(project,String(args.mapId),area?{area}:{});
  },
}];
