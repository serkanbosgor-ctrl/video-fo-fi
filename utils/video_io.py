import cv2
import numpy as np
from pathlib import Path
from utils.logger import log

class VideoReader:
    def __init__(self,path):
        self.path=Path(path)
        self.cap=cv2.VideoCapture(str(self.path))
        if not self.cap.isOpened():raise IOError(f'Cannot open: {path}')
        self.fps=self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count=int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width=int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height=int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        log(f'Loaded: {self.path.name} | {self.fps}fps | {self.frame_count}f','success')
    @property
    def duration(self):return self.frame_count/self.fps
    def iter_frames(self,step=1):
        self.cap.set(cv2.CAP_PROP_POS_FRAMES,0);idx=0
        while True:
            ret,frame=self.cap.read()
            if not ret:break
            if idx%step==0:yield idx,frame
            idx+=1
    def release(self):self.cap.release()
    def __enter__(self):return self
    def __exit__(self,*_):self.release()
