class Timecode:
    def __init__(self,hours=0,minutes=0,seconds=0,frames=0,fps=24):
        self.hours=hours;self.minutes=minutes;self.seconds=seconds;self.frames=frames;self.fps=fps
    @classmethod
    def from_frame(cls,frame,fps=24.0):
        t=frame/fps;h=int(t//3600);m=int((t%3600)//60);s=int(t%60);f=int((t-int(t))*fps)
        return cls(h,m,s,f,fps)
    @classmethod
    def from_seconds(cls,seconds,fps=24.0):
        return cls.from_frame(int(seconds*fps),fps)
    def to_seconds(self):
        return self.hours*3600+self.minutes*60+self.seconds+self.frames/self.fps
    def to_frame(self):
        return int(self.to_seconds()*self.fps)
    def __str__(self):
        return f'{self.hours:02}:{self.minutes:02}:{self.seconds:02}:{self.frames:02}'
