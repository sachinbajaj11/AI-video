import os
from rembg import remove, new_session
from PIL import Image
from io import BytesIO
from multiprocessing import Pool, cpu_count

INPUT_FRAMES_DIR = "speaker_frames"
OUTPUT_DIR = "output_final"
VALID_EXT = (".png", ".jpg", ".jpeg")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Use better model
session = new_session("u2net_human_seg")

def process_frame(file):
    if not file.lower().endswith(VALID_EXT):
        return

    input_path = os.path.join(INPUT_FRAMES_DIR, file)
    output_path = os.path.join(OUTPUT_DIR, file)

    with open(input_path, "rb") as f:
        result = remove(
            f.read(),
            session=session,
            alpha_matting=True,
            alpha_matting_foreground_threshold=240,
            alpha_matting_background_threshold=10,
            alpha_matting_erode_size=5,
        )

    img = Image.open(BytesIO(result)).convert("RGBA")
    img.save(output_path)
    print(f"DONE | {file}")

if __name__ == "__main__":
    files = sorted(os.listdir(INPUT_FRAMES_DIR))
    workers = max(1, cpu_count() - 1)

    with Pool(workers) as p:
        p.map(process_frame, files)

    print("\nAll frames processed.")
