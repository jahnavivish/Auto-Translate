import sys
sys.path.append("")

from src.process import diarize

output = diarize("/Users/jahnavivishnubhotla/auto-translate/media/audios/test.wav")

print(output)


