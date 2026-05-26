import subprocess
import whisper

def extract_audio(video_path, audio_path):
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",           # strip video, audio only
        "-ac", "1",
        "-ar", "16000",
        "-acodec", "pcm_s16le",  # force WAV compatible codec
        audio_path
    ]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(result.stderr)  # print ffmpeg output so you see what's happening


def transcribe_audio(audio_path, output_txt):
    model = whisper.load_model("base")  # use "small" or "medium" for better accuracy
    result = model.transcribe(audio_path)
    
    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(result["text"])

def process_video(video_path):
    audio_path = "input/audio.wav"
    script_path = "input/script.txt"

    extract_audio(video_path, audio_path)
    transcribe_audio(audio_path, script_path)

    print("Transcript saved to script.txt")

# Run
process_video("input/video.mp4")
