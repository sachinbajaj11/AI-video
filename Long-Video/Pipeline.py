import subprocess
import sys
from pathlib import Path

STAGES = [
    "1-Audio.py",
    "2-Transcribe.py",
    "3-AI.py",
    "4-Breaker.py",
    "5-upload.py"
]

def run(stage: str):
    stage_path = Path(stage)

    if not stage_path.exists():
        print(f"❌ Stage not found: {stage}")
        sys.exit(1)

    print(f"\n🚀 Running stage → {stage}")

    result = subprocess.run(
        [sys.executable, stage],
        text=True
    )

    if result.returncode != 0:
        print(f"❌ Stage failed → {stage}")
        sys.exit(result.returncode)

    print(f"✅ Stage completed → {stage}")

if __name__ == "__main__":
    for stage in STAGES:
        run(stage)