import numpy as np
import cv2
from enum import Enum
from dataclasses import dataclass
from typing import List
from core.scene_detector import Scene
from utils.logger import log

class ShotType(str,Enum):
    EXTREME_WIDE='EWS';WIDE='WS';MEDIUM_WIDE='MWS';MEDIUM='MS'
    MEDIUM_CLOSE='MCU';CLOSE_UP='CU';EXTREME_CLOSE='ECU';UNKNOWN='UNK'

class Movement(str,Enum):
    STATIC='static';PAN='pan';DOLLY='dolly';HANDHELD='handheld'

@dataclass
class ShotAnalysis:
    scene:Scene;shot_type:ShotType;movement:Movement
    avg_brightness:float;avg_saturation:float;motion_score:float;face_ratio:float
    def __str__(self):return f'[{self.scene.index:03}] {self.shot_type.value} | {self.movement.value} | brightness={self.avg_brightness:.1f}'

class ShotAnalyzer:
    FACE_CASCADE=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
    def analyze(self,scenes):
        results=[]
        for scene in scenes:
            if scene.keyframe is None:continue
            a=self._analyze_scene(scene);log(str(a),'cut');results.append(a)
        return results
    def _analyze_scene(self,scene):
        f=scene.keyframe;gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        br=float(np.mean(hsv[:,:,2]));sat=float(np.mean(hsv[:,:,1]))
        fr=self._face_ratio(gray,f.shape);st=self._classify_shot(fr)
        mo=self._motion_score(gray);mv=self._classify_movement(mo)
        return ShotAnalysis(scene,st,mv,br,sat,mo,fr)
    def _face_ratio(self,gray,shape):
        faces=self.FACE_CASCADE.detectMultiScale(gray,1.1,4)
        if len(faces)==0:return 0.0
        return min(sum(w*h for _,_,w,h in faces)/(shape[0]*shape[1]),1.0)
    def _classify_shot(self,fr):
        if fr>0.35:return ShotType.EXTREME_CLOSE
        if fr>0.20:return ShotType.CLOSE_UP
        if fr>0.10:return ShotType.MEDIUM_CLOSE
        if fr>0.04:return ShotType.MEDIUM
        if fr>0.01:return ShotType.MEDIUM_WIDE
        return ShotType.WIDE
    def _motion_score(self,gray):
        return float(np.clip(1.0-cv2.Laplacian(gray,cv2.CV_64F).var()/500.0,0,1))
    def _classify_movement(self,m):
        if m<0.2:return Movement.STATIC
        if m<0.5:return Movement.PAN
        if m<0.75:return Movement.DOLLY
        return Movement.HANDHELD
