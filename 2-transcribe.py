import os
import json
import whisper
import re

# =========================
# CONFIG
# =========================
AUDIO_PATH = "input/audio.wav"
OUTPUT_DIR = "output"

TRANSCRIPT_TXT = os.path.join(OUTPUT_DIR, "transcript.txt")
WORDS_JSON = os.path.join(OUTPUT_DIR, "words.json")
SENTENCES_JSON = os.path.join(OUTPUT_DIR, "sentences.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# 1️⃣ LOAD WHISPER
# =========================
print("⏳ Transcribing audio...")
model = whisper.load_model("base")

result = model.transcribe(
    AUDIO_PATH,
    word_timestamps=True,
    verbose=False
)

# =========================
# 2️⃣ FULL CLEAN TRANSCRIPT
# =========================
full_text = result["text"].strip()

with open(TRANSCRIPT_TXT, "w", encoding="utf-8") as f:
    f.write(full_text)

print("✅ Transcript saved")

# =========================
# 3️⃣ WORD-LEVEL TIMESTAMPS
# =========================
words = []

for seg in result["segments"]:
    for w in seg.get("words", []):
        words.append({
            "word": w["word"].strip(),
            "start": round(w["start"], 3),
            "end": round(w["end"], 3)
        })

with open(WORDS_JSON, "w", encoding="utf-8") as f:
    json.dump(words, f, indent=2)

print("✅ Word timestamps saved")

# =========================
# 4️⃣ SIMPLE SENTENCE SPLIT
# =========================
sentences = re.split(r'(?<=[.!?]) +', full_text)

clean_sentences = []
current_index = 0

for sentence in sentences:
    sentence_words = sentence.split()
    if not sentence_words:
        continue

    start_time = words[current_index]["start"]
    end_time = words[current_index + len(sentence_words) - 1]["end"]

    clean_sentences.append({
        "text": sentence.strip(),
        "start": round(start_time, 2),
        "end": round(end_time, 2),
        "duration": round(end_time - start_time, 2)
    })

    current_index += len(sentence_words)

with open(SENTENCES_JSON, "w", encoding="utf-8") as f:
    json.dump(clean_sentences, f, indent=2)

print("✅ Sentences saved")
print(f"📊 Total sentences: {len(clean_sentences)}")
