import json
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
REMOTION_DIR = SCRIPT_DIR / "remotion-renderer"
REMOTION_ENTRY = "src/index.ts"

OUTPUT_DIR = SCRIPT_DIR / "remotion-renderer/public/Remotion_Video_Output"
OUTPUT_DIR.mkdir(exist_ok=True)

EDIT_PLAN_PATH = SCRIPT_DIR / "output" / "edit_plan.json"

RENDER_FLAGS = [
    "--codec=h264",
    "--crf=18",
    "--pix-fmt=yuv420p",
]

# =====================================================
# UTILS
# =====================================================

def run(cmd, cwd=None) -> str:
    print("Running:", " ".join(cmd))

    result = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
    )

    stdout = result.stdout.decode("utf-8", errors="ignore")
    stderr = result.stderr.decode("utf-8", errors="ignore")

    if result.returncode != 0:
        print("\n❌ COMMAND FAILED")
        print("STDOUT:\n", stdout)
        print("STDERR:\n", stderr)
        sys.exit(result.returncode)

    return stdout

# =====================================================
# DISCOVER SCENE COMPOSITIONS
# =====================================================

def get_scene_compositions() -> list[str]:
    """
    Returns ['Scene001', 'Scene002', ...]
    """
    output = run(
        ["npx.cmd", "--yes", "remotion", "compositions", REMOTION_ENTRY],
        cwd=REMOTION_DIR,
    )

    scenes = []
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("Scene") and not line.startswith("SceneFinal"):
            scenes.append(line.split()[0])

    return scenes


# =====================================================
# RENDER ONE SCENE
# =====================================================

def render_scene(scene_id: str, index: int, total: int) -> Path:
    output_path = OUTPUT_DIR / f"{scene_id}.mp4"

    cmd = [
        "npx.cmd",
        "--yes",
        "remotion",
        "render",
        REMOTION_ENTRY,
        scene_id,
        str(output_path),
        *RENDER_FLAGS,
    ]

    run(cmd, cwd=REMOTION_DIR)

    if not output_path.exists():
        sys.exit(1)

    size_mb = output_path.stat().st_size / (1024 * 1024)

    return output_path


# =====================================================
# MAIN
# =====================================================

def main():
    # -------------------------------------------------
    # Load edit plan
    # -------------------------------------------------
    with EDIT_PLAN_PATH.open("r", encoding="utf-8") as f:
        edit_plan = json.load(f)

    # -------------------------------------------------
    # Map SceneXXX → edit_plan block
    # -------------------------------------------------
    scene_to_block = {}
    for block in edit_plan:
        sid = block.get("sentence_id")
        if sid is not None:
            scene_to_block[f"Scene{sid:03d}"] = block

    # -------------------------------------------------
    # Discover compositions
    # -------------------------------------------------
    scenes = get_scene_compositions()
    if not scenes:
        sys.exit(1)


    # -------------------------------------------------
    # Render scenes (RESUMABLE)
    # -------------------------------------------------
    rendered = 0
    skipped = 0

    for i, scene_id in enumerate(scenes, 1):
        block = scene_to_block.get(scene_id)
        
        if not block:
            continue

        if "render" not in block or not block["render"]:
            continue

        expected_path = OUTPUT_DIR / f"{scene_id}.mp4"
        existing_video = block.get("render", {}).get("video")

        # ✅ SKIP if already rendered
        if existing_video and expected_path.exists():
            skipped += 1
            continue

        # ▶ Render
        video_path = render_scene(scene_id, i, len(scenes))

        # Write MP4 path back
        if "render" not in block or not block["render"]:
            continue

        block["render"]["video"] = str(
            video_path.relative_to(SCRIPT_DIR).as_posix()
        )

        rendered += 1

        # 🔐 Save after EACH successful render (crash-safe)
        with EDIT_PLAN_PATH.open("w", encoding="utf-8") as f:
            json.dump(edit_plan, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
