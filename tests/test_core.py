import numpy as np
from utils.timecode import Timecode
from models.embeddings import ImageEmbedder, TextEmbedder, SceneTextMatcher


def test_timecode_from_frame():
    tc = Timecode.from_frame(24, fps=24.0)
    assert tc.seconds == 1
    assert tc.frames == 0
    print("OK test_timecode_from_frame")


def test_timecode_from_seconds():
    tc = Timecode.from_seconds(90.5, fps=24.0)
    assert tc.minutes == 1
    assert tc.seconds == 30
    print("OK test_timecode_from_seconds")


def test_timecode_str():
    tc = Timecode(0, 1, 30, 12)
    assert str(tc) == "00:01:30:12"
    print("OK test_timecode_str")


def test_image_embedder():
    embedder = ImageEmbedder()
    fake_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    vec = embedder.embed(fake_frame)
    assert vec.shape == (96,)
    assert abs(np.linalg.norm(vec) - 1.0) < 1e-5
    print("OK test_image_embedder")


def test_text_embedder():
    embedder = TextEmbedder()
    vec = embedder.embed("tension")
    assert vec.shape == (5,)
    sim = embedder.similarity("tension", "tension")
    assert abs(sim - 1.0) < 1e-5
    print("OK test_text_embedder")


def test_text_similarity_different():
    embedder = TextEmbedder()
    sim = embedder.similarity("romance", "action")
    assert sim == 0.0
    print("OK test_text_similarity_different")


if __name__ == "__main__":
    test_timecode_from_frame()
    test_timecode_from_seconds()
    test_timecode_str()
    test_image_embedder()
    test_text_embedder()
    test_text_similarity_different()
    print("\nAll tests passed!")