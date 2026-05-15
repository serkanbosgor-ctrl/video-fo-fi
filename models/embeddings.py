import numpy as np
from utils.logger import log


class ImageEmbedder:
    def embed(self, frame) -> np.ndarray:
        import cv2
        resized = cv2.resize(frame, (64, 64))
        hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
        h_hist = cv2.calcHist([hsv], [0], None, [32], [0, 180]).flatten()
        s_hist = cv2.calcHist([hsv], [1], None, [32], [0, 256]).flatten()
        v_hist = cv2.calcHist([hsv], [2], None, [32], [0, 256]).flatten()
        vec = np.concatenate([h_hist, s_hist, v_hist])
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else vec

    def similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        return float(np.dot(a, b))


class TextEmbedder:
    TONE_VECTORS = {
        "tension":    np.array([1,0,0,0,0], dtype=float),
        "romance":    np.array([0,1,0,0,0], dtype=float),
        "action":     np.array([0,0,1,0,0], dtype=float),
        "melancholy": np.array([0,0,0,1,0], dtype=float),
        "comedy":     np.array([0,0,0,0,1], dtype=float),
        "neutral":    np.array([0.2,0.2,0.2,0.2,0.2], dtype=float),
    }

    def embed(self, tone: str) -> np.ndarray:
        vec = self.TONE_VECTORS.get(tone, self.TONE_VECTORS["neutral"])
        return vec / np.linalg.norm(vec)

    def similarity(self, tone_a: str, tone_b: str) -> float:
        return float(np.dot(self.embed(tone_a), self.embed(tone_b)))


class SceneTextMatcher:
    def __init__(self, visual_weight=0.6, text_weight=0.4):
        self.visual_weight = visual_weight
        self.text_weight = text_weight
        self.img_embedder = ImageEmbedder()
        self.txt_embedder = TextEmbedder()

    def match_score(self, scene_frame, scene_tone: str, beat_tone: str) -> float:
        img_vec = self.img_embedder.embed(scene_frame)
        txt_sim = self.txt_embedder.similarity(scene_tone, beat_tone)
        visual_sim = float(np.mean(img_vec))
        return visual_sim * self.visual_weight + txt_sim * self.text_weight

    def best_match(self, scenes, analyses, beat_tone: str):
        best_score = -1
        best = None
        for analysis in analyses:
            if analysis.scene.keyframe is None:
                continue
            score = self.match_score(analysis.scene.keyframe, analysis.shot_type.value, beat_tone)
            if score > best_score:
                best_score = score
                best = analysis
        log(f"Best match for tone={beat_tone} -> score={best_score:.3f}", "info")
        return best