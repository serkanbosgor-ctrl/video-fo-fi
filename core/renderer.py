import os
from dataclasses import dataclass
from typing import List
from utils.logger import log
from core.editor import EditDecision


@dataclass
class RenderConfig:
    output_path: str = "outputs/output.mp4"
    fps: float = 24.0
    resolution: tuple = (1920, 1080)
    codec: str = "libx264"
    audio: bool = False


class Renderer:
    def __init__(self, source_video: str, config: RenderConfig = None):
        self.source_video = source_video
        self.config = config or RenderConfig()
        os.makedirs(os.path.dirname(self.config.output_path), exist_ok=True)

    def render(self, edl: List[EditDecision]) -> str:
        try:
            from moviepy.editor import VideoFileClip, concatenate_videoclips
        except ImportError:
            log("moviepy not installed. Run: pip install moviepy", "error")
            return ""

        log(f"Rendering {len(edl)} cuts from {self.source_video}", "info")
        source = VideoFileClip(self.source_video)
        clips = []

        for decision in edl:
            if decision.source_scene is None:
                continue
            t_in = decision.in_point.to_seconds()
            t_out = decision.out_point.to_seconds()
            if t_out <= t_in:
                continue
            try:
                clip = source.subclip(t_in, t_out)
                if decision.transition == "dissolve" and clips:
                    clip = clip.crossfadein(0.5)
                clips.append(clip)
                log(f"Cut {decision.index:03} | {t_in:.2f}s -> {t_out:.2f}s | {decision.transition}", "cut")
            except Exception as e:
                log(f"Skipping cut {decision.index}: {e}", "warning")

        if not clips:
            log("No clips to render.", "error")
            return ""

        final = concatenate_videoclips(clips, method="compose")
        final.write_videofile(
            self.config.output_path,
            fps=self.config.fps,
            codec=self.config.codec,
            audio=self.config.audio,
            logger=None,
        )
        source.close()
        log(f"Render complete: {self.config.output_path}", "success")
        return self.config.output_path