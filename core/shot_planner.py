from dataclasses import dataclass
from typing import List
from core.script_parser import ScriptBeat
from utils.logger import log

TONE_GRAMMAR={'tension':['WS','MS','CU','ECU','CU'],'romance':['MS','MCU','CU','ECU'],'action':['EWS','WS','MS','CU','EWS'],'melancholy':['EWS','WS','MCU','CU'],'comedy':['MS','WS','MCU','MS'],'neutral':['WS','MS','CU']}
TONE_PACING={'tension':1.5,'romance':4.0,'action':0.8,'melancholy':5.0,'comedy':2.5,'neutral':3.0}

@dataclass
class PlannedShot:
    beat_index:int;slug:str;shot_type:str;suggested_duration:float
    character:str='';dialogue_line:str='';note:str=''
    def __str__(self):return f'Beat {self.beat_index:03} | {self.slug[:30]} | {self.shot_type} | {self.suggested_duration:.1f}s'

class ShotPlanner:
    def plan(self,beats):
        all_shots=[]
        for beat in beats:
            for i,st in enumerate(TONE_GRAMMAR.get(beat.emotional_tone,['WS','MS','CU'])):
                dl=beat.dialogue[i] if i<len(beat.dialogue) else ''
                s=PlannedShot(beat.index,beat.slug,st,TONE_PACING.get(beat.emotional_tone,3.0),beat.character or '',dl,f'tone={beat.emotional_tone}')
                log(str(s),'cut');all_shots.append(s)
        log(f'Total: {len(all_shots)} shots','success');return all_shots
