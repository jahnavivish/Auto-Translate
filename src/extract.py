from importlib.resources.abc import TraversableResources
import os
import sys

import json
import yt_dlp
from pydub import AudioSegment


# command line
if len(sys.argv) <2:
    print("Please use this format:\n\n python extract.py ""Youtube URL"" custom_name")
    sys.exit(1)

yt_url = sys.argv[1]

# Validate URL format
if not ("youtube.com" in yt_url or "youtu.be" in yt_url):
    print(f"Error: Invalid YouTube URL: {yt_url}")
    print("Please provide a valid YouTube URL (youtube.com or youtu.be)")
    sys.exit(1)

if len(sys.argv) >= 3:
    name = sys.argv[2]
else:
    name = yt_url.split("v=")[-1]
#extract audio

videoDir = "media/videos"
audioDir = "media/audios"

os.makedirs(videoDir, exist_ok=True)
os.makedirs(audioDir, exist_ok=True)

#Download the video

'''

Jahnavi's notes! 

yt-dlp can help us download videos from video sites in general but mainly youtube

you have to create a YoutubeDL instance with options and then call the download method on that instance
for our purposes, it can do things like 
- get video metadata
- finding the best video/audio streams
- download video/audio

things to use for our case

when it comes to options, we have ydl_opts 

'format' option which can control which streams are downloaded. 
we want the best so 

"bestvideo+bestaudio/best"
- [to the tune of PPAP] 
- i have a best video, i have a best audio.... UUNNHHH, best video-audio!!!

or 

"bestaudio"
- self explanatory

btw we have an ffmpeg dependency here 

'outtmpl' is our output template
- use this to control output filename and path, otherwise auto-generates filenames

were gonna use the download() method 
- actually expects a list of URLs, even if we only have one. 
usage: ydl.download([yt_url])





'''

print("Downloading video and audio...")
ydl_opts = {
    "format": "bestvideo+bestaudio/best",
    "outtmpl": f"{videoDir}/{name}.%(ext)s",
}

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(yt_url, download=True)
        video_path = ydl.prepare_filename(info)
except Exception as e:
    print(f"Error downloading video: {e}")
    sys.exit(1)

# Validate downloaded file
if not os.path.exists(video_path):
    print(f"Error: Downloaded file not found: {video_path}")
    sys.exit(1)

file_size = os.path.getsize(video_path)
if file_size == 0:
    print(f"Error: Downloaded file is empty: {video_path}")
    sys.exit(1)

print(f"Downloaded: {video_path} ({file_size / (1024*1024):.2f} MB)")

# Extract audio from video
print("Extracting audio...")
try:
    audio = AudioSegment.from_file(video_path)
    audio_path = f"{audioDir}/{name}.wav"
    audio.export(audio_path, format="wav")
except Exception as e:
    print(f"Error extracting audio: {e}")
    sys.exit(1)

# Validate extracted audio file
if not os.path.exists(audio_path):
    print(f"Error: Extracted audio file not found: {audio_path}")
    sys.exit(1)

audio_size = os.path.getsize(audio_path)
if audio_size == 0:
    print(f"Error: Extracted audio file is empty: {audio_path}")
    sys.exit(1)

print(f"Audio extracted: {audio_path} ({audio_size / (1024*1024):.2f} MB)")





