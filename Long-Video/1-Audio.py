import subprocess

def extract_audio(video_path, audio_path):
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-ac", "1",
        "-ar", "16000",
        audio_path
    ]
    subprocess.run(cmd, check=True)

extract_audio("input/video.mp4", "input/audio.wav")
