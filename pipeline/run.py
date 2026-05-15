import argparse
from utils.video_io import VideoReader
from utils.logger import log
from core.scene_detector import SceneDetector
from core.shot_analyzer import ShotAnalyzer
from core.script_parser import ScriptParser
from core.shot_planner import ShotPlanner
from core.editor import AutoEditor

def run(video_path,script_path):
    log('='*50,'info')
    log('  CINEMATIC ENGINE','success')
    log('='*50,'info')
    with VideoReader(video_path) as reader:
        scenes=SceneDetector().detect(reader)
    analyses=ShotAnalyzer().analyze(scenes)
    beats=ScriptParser().parse(script_path)
    planned=ShotPlanner().plan(beats)
    edl=AutoEditor().edit(planned,analyses)
    for d in edl:log(str(d),'cut')
    log(f'Done. {len(edl)} cuts.','success')
    return edl

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True)
    p.add_argument('--script',required=True)
    a=p.parse_args()
    run(a.input,a.script)
