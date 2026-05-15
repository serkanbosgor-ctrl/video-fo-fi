import re
from dataclasses import dataclass,field
from typing import List,Optional
from utils.logger import log

TONE_KEYWORDS={'tension':['gun','knife','run','chase','scream','fear','dark'],'romance':['love','kiss','touch','whisper','eyes','heart'],'action':['fight','explode','crash','fire','jump','attack'],'melancholy':['cry','tears','alone','silence','memory','gone'],'comedy':['laugh','joke','ridiculous','absurd','silly']}

@dataclass
class ScriptBeat:
    index:int;slug:str;action:str
    dialogue:List[str]=field(default_factory=list)
    character:Optional[str]=None;emotional_tone:str='neutral'
    def __str__(self):return f'[{self.index:03}] {self.slug} | tone={self.emotional_tone}'

class ScriptParser:
    SLUG_RE=re.compile(r'^(INT[.]|EXT[.]|INT/EXT[.]|I/E[.])\s+.+$',re.IGNORECASE)
    def parse(self,path):
        with open(path,'r',encoding='utf-8') as f:lines=f.readlines()
        beats,cs=[],['']
        ca,cd=[],[]
        cc,bi,ind=[None],[0],[False]
        def flush():
            if cs[0]:
                beats.append(ScriptBeat(bi[0],cs[0],' '.join(ca),list(cd),cc[0],self._detect_tone(' '.join(ca+cd))))
                bi[0]+=1
            ca.clear();cd.clear();ind[0]=False;cc[0]=None
        for raw in lines:
            line=raw.strip()
            if not line:ind[0]=False;continue
            if self.SLUG_RE.match(line):flush();cs[0]=line
            elif line.isupper() and len(line)<40:cc[0]=line;ind[0]=True
            elif ind[0]:cd.append(line)
            else:ca.append(line)
        flush()
        log(f'Parsed {len(beats)} beats.','success');return beats
    def _detect_tone(self,text):
        t=text.lower()
        scores={tone:sum(t.count(k) for k in kws) for tone,kws in TONE_KEYWORDS.items()}
        best=max(scores,key=scores.get)
        return best if scores[best]>0 else 'neutral'
