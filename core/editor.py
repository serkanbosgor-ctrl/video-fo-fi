from dataclasses import dataclass
from typing import List,Optional
from core.scene_detector import Scene
from core.shot_analyzer import ShotAnalysis
from core.shot_planner import PlannedShot
from utils.timecode import Timecode
from utils.logger import log

SHOT_PRIORITY={'ECU':['ECU','CU','MCU'],'CU':['CU','MCU','MS'],'MCU':['MCU','MS','CU'],'MS':['MS','MWS','MCU'],'MWS':['MWS','WS','MS'],'WS':['WS','EWS','MWS'],'EWS':['EWS','WS'],'UNK':['MS','WS']}
TONE_TRANSITION={'tension':'cut','romance':'dissolve','action':'cut','melancholy':'dissolve','comedy':'cut','neutral':'cut'}

@dataclass
class EditDecision:
    index:int;planned:PlannedShot;source_scene:Optional[Scene]
    in_point:Timecode;out_point:Timecode;transition:str='cut'
    def __str__(self):
        src=f'Scene {self.source_scene.index}' if self.source_scene else 'NO_MATCH'
        return f'EDL {self.index:03} | {self.planned.shot_type} -> {src} | {self.in_point} -> {self.out_point} | {self.transition}'

class AutoEditor:
    def edit(self,planned_shots,analyses):
        edl,used=[],set()
        for i,shot in enumerate(planned_shots):
            m=self._find_match(shot,analyses,used)
            if m:
                used.add(m.scene.index);in_tc=m.scene.start_tc
                out_sec=min(in_tc.to_seconds()+shot.suggested_duration,m.scene.end_tc.to_seconds())
                out_tc=Timecode.from_seconds(out_sec,m.scene.fps)
            else:in_tc=out_tc=Timecode()
            tone=shot.note.split('=')[-1] if '=' in shot.note else 'neutral'
            d=EditDecision(i,shot,m.scene if m else None,in_tc,out_tc,TONE_TRANSITION.get(tone,'cut'))
            log(str(d),'cut');edl.append(d)
        log(f'EDL complete: {len(edl)} decisions','success');return edl
    def _find_match(self,shot,analyses,used):
        for p in SHOT_PRIORITY.get(shot.shot_type,['MS']):
            for a in analyses:
                if a.scene.index not in used and a.shot_type.value==p:return a
        for a in analyses:
            if a.scene.index not in used:return a
        return None
