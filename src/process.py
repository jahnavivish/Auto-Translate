import whisper # OpenAI for transcription
from pyannote.audio import Pipeline #distinguish between speakers
from pyannote.audio.pipelines.utils.hook import ProgressHook
from pydub import AudioSegment #pydub is for audio processing like manipulating audio.
import numpy as np
import os
from dotenv import load_dotenv #for access token ie 


load_dotenv()

import os 
import json #in case we want to save load transcriptions durrh
from typing import List, Dict, Optional

import soundfile


'''
**Group B: Speech Processing**
- Transcribes speech
- Identifies speakers
- Extracts voice samples

here we handle transcription and formatting the transcript with timestamps

we should transcribe short videos quickly and handle longer ones in chunks so we dont overload RAM. whisper loads all of the audio in its entirety to memory.
'''


def transcribe(audio_path, model_size="base", language=None):

    '''
    using whisper to transcribe audios!
    
    audio_path - path to audio file duh
    model_size - specifies the whisper model like tiny, base, small, etc
    language - what language we're looking to transcribe. keeping None leads to auto detect.'''

    model = whisper.load_model(model_size)

    audio = AudioSegment.from_file(audio_path)
    duration = len(audio)/1000 #seconds


    #if we need to transcribe longer than 5 minutes, let's get more complicated and thorough with the chunking. else do it all at once

    if duration > 300:
        segments = transcribe_long(audio_path, model, language, duration)
    else:
        result = model.transcribe(
            
            audio_path,
            language = language, #bc of auto detect
            word_timestamps=True,
            no_speech_threshold=0.4, #the lower this number is, the less sensitive it'll be to pauses in speech to stop the transcription
            condition_on_previous_text = True,
            fp16 = False,

        )
        segments = result["segments"]

    #long or short everything will get formatted uniformly.
    return format_segments(segments)


def transcribe_long(audio_path, model, language, duration):

    #passing all chunks into a numpy array to keep a track of everything at once

    chunk_length = 120 #2 minute chunks of audio
    overlap = 20 #overlap 20 seconds so we can preserve context
    all_segments = []

    print(f"Processin' {duration:.1f}")

    audio = AudioSegment.from_file(audio_path)
    sample_rate = audio.frame_rate

    for start in range(0, int(duration), chunk_length - overlap):
        end = min(start+chunk_length, duration)
        print(f"processing: {start:.1f}s out of {end:.1f}s")


        chunk = audio[int(start*1000):int(end*1000)]

        audio_array = np.array(chunk.get_array_of_samples())

        result = model.transcribe(
            
            audio_array,
            language = language, #bc of auto detect
            word_timestamps=True,
            no_speech_threshold=0.4, #the lower this number is, the less sensitive it'll be to pauses in speech to stop the transcription
            condition_on_previous_text = True,
            fp16 = False,
            verbose = False

        )

        for segment in result["segments"]:  #remember, these are segments of the chunks themselves.
            segment["start"] += start       #so we're adding the start of the chunk to both so we actually get the real timestamp. 
            segment["end"] += start
            all_segments.append(segment)

    
    return remove_overlaps(all_segments)


def remove_overlaps(segments):

    if not segments:
        return segments

    segments.sort(key = lambda x: x["start"] )

    cleaned = []

    for segment in segments:
        
        if not cleaned: #if nothing, just add the first segment
            cleaned.append(segment)

        else:
            prev = cleaned[-1]

            overlap = min(segment["end"], prev["end"]) - max(segment["start"], prev["start"])

            if overlap > 1.0:
                prev_text = prev["text"].strip()
                segment_text = segment["text"].strip()
                ending_punctuation = [".","!","?"] #FUTURE TODO: add japanese puncts when doing bidirectional translation.

                if segment_text.endswith(ending_punctuation) and not prev_text.endswith(ending_punctuation):
                    cleaned[-1] = segment
                elif len(segment_text) > len(prev_text):
                    cleaned[-1] = segment
            else:
                cleaned.append(segment)

    return cleaned


def format_segments(segments):

    formatted = []

    for i, segment in enumerate(segments):

        #we're gonan take the previous and next segments and save them as context for when we translate.
    
        prev = segments[i-1]["text"].strip() if i > 0 else ""
        next = segments[i+1]["text"].strip() if i < len(segments)-1 else ""

        formatted.append(
            {

                "text":segment["text"].strip(),
                "start":segment["start"],
                "end": segment["end"],
                "words": segment.get("words", []), #word time stamps for cloning voice
                "prev_context": prev,
                "next_context": next,
                "confidence": 1.0 - segment.get("no_speech_prob", 0) #whisper can help us get confidence for accuract/likelihood that there's no speech/noisy sound

            }
        )

    return formatted

'''

Diarize - Separate Speakers. We want to separate the speakers so when we
clone the voices, we can focus on cloning and translating the main voice
so it wouldn't impact our output.

'''

def diarize(audio_path, segments = None):

    token = os.getenv("HUGGINGFACE_TOKEN")

    if not token:
        raise ValueError("invalid huggingface token")
    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-community-1",
        token=token)

    diarization = pipeline(audio_path)
    # audio = AudioSegment.from_file(audio_path)

    output = []

    for turn,_, speaker in diarization.itertracks(yield_label = True): #the _ is because we arent thinking about the track
        output.append({
            "start" : turn.start,
            "end" : turn.end, 
            "speaker" : speaker
        })

    return output











