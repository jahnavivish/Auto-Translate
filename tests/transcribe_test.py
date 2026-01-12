import sys
sys.path.append('.')

from src.process import transcribe

segments = transcribe("media/audios/test_video.wav", model_size="tiny")
print(f"Got {len(segments)} segments")
print(segments if segments else "No segments")