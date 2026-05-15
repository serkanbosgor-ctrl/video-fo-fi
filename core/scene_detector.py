import numpy as np
import cv2
from dataclasses import dataclass,field
from typing import List
from utils.video_io import VideoReader
from utils.timecode import Timecode
from utils.logger import log

@dataclass
class Scene:
    index:int;start_frame:int;end_frame:int;fps:float
    keyframe:object=field(default=None,repr=False)
    @property
    def start_tc(self):return Timecode.from_frame(self.start_frame,self.fps)
    @property
    def end_tc(self):return Timecode.from_frame(self.end_frame,self.fps)
    @property
    def duration(self):return(self.end_frame-self.start_frame)/self.fps
    def __str__(self):return f'Scene {self.index:03} | {self.start_tc} -> {self.end_tc} | {self.duration:.2f}s'

class SceneDetector:
    def __init__(self,threshold=30.0,min_scene_len=15,edge_weight=0.3):
        self.threshold=threshold;self.min_scene_len=min_scene_len;self.edge_weight=edge_weight
    def _hist(self,frame):
        hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
        h=cv2.calcHist([hsv],[0,1],None,[50,60],[0,180,0,256])
        cv2.normalize(h,h);return h.flatten()
    def _frame_diff(self,f1,f2):
        hd=cv2.compareHist(self._hist(f1),self._hist(f2),cv2.HISTCMP_CHISQR)
        e1=cv2.Canny(cv2.cvtColor(f1,cv2.COLOR_BGR2GRAY),50,150)
        e2=cv2.Canny(cv2.cvtColor(f2,cv2.COLOR_BGR2GRAY),50,150)
        ed=float(np.mean(np.abs(e1.astype(float)-e2.astype(float))))
        return hd*(1-self.edge_weight)+ed*self.edge_weight
    def detect(self,reader):
        scenes,prev,scene_start,idx=[],None,0,0
        log(f'Scene detection -> threshold={self.threshold}','info')
        for i,frame in reader.iter_frames():
            if prev is not None:
                if self._frame_diff(prev,frame)>self.threshold and i-scene_start>=self.min_scene_len:
                    idx+=1;s=Scene(idx,scene_start,i-1,reader.fps,prev.copy())
                    scenes.append(s);log(str(s),'scene');scene_start=i
            prev=frame
        if prev is not None:
            scenes.append(Scene(idx+1,scene_start,reader.frame_count-1,reader.fps,prev.copy()))
        log(f'Total scenes: {len(scenes)}','success');return scenes
