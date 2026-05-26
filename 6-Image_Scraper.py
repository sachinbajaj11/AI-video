import json
import hashlib
import requests
from pathlib import Path
from serpapi import GoogleSearch

# ================= CONFIG =================

EDIT_PLAN_PATH = "output/edit_plan_enhanced.json"

SERPAPI_KEY = "d86b1cfc120d957d1b0a17f372731088566f83962759fc50988df935b4620012"

ASSETS_DIR = Path("assets/images")

IMAGE_TYPES = ["brand", "product", "concept"]

# ================= UTILS =================

def ensure_dirs():
    for t in IMAGE_TYPES:
        (ASSETS_DIR / t).mkdir(parents=True, exist_ok=True)


def safe_filename(text: str) -> str:
    h = hashlib.md5(text.encode("utf-8")).hexdigest()[:10]
    clean = "".join(c for c in text.lower() if c.isalnum() or c == " ")
    return clean.replace(" ", "_")[:30] + "_" + h


def get_extension_from_url(url: str) -> str:
    ext = Path(url).suffix.lower()
    if ext in [".jpg", ".jpeg", ".png", ".webp", ".svg"]:
        return ext
    return ".jpg"


# ================= IMAGE FETCH =================

def fetch_image_serpapi(query: str):
    params = {
        "engine": "google_images",
        "q": query,
        "google_domain": "google.com",
        "hl": "en",
        "gl": "us",
        "num": 5,
        "api_key": SERPAPI_KEY,
    }

    results = GoogleSearch(params).get_dict()
    images = results.get("images_results", [])

    for img in images:
        url = img.get("original")
        if not url:
            continue

        try:
            resp = requests.get(
                url,
                timeout=8,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            resp.raise_for_status()
            return resp.content, url

        except Exception:
            continue

    return None, None


# ================= MAIN PIPELINE =================

def process_edit_plan():
    ensure_dirs()

    with open(EDIT_PLAN_PATH, "r", encoding="utf-8") as f:
        plan = json.load(f)

    for item in plan:
        image = item.get("image")

        if not image or image.get("use") is not True:
            continue

        query = image.get("query")
        img_type = image.get("type", "concept")

        if not query:
            continue

        print(f"📥 Fetching image → {query}")

        data, source_url = fetch_image_serpapi(query)

        if not data:
            print("⚠️ No image found, skipping")
            continue

        filename = safe_filename(query)
        ext = get_extension_from_url(source_url)
        target_dir = ASSETS_DIR / img_type
        target_dir.mkdir(parents=True, exist_ok=True)

        save_path = target_dir / f"{filename}{ext}"

        with open(save_path, "wb") as f:
            f.write(data)

        image["asset"] = {
            "source": "serpapi_google_images",
            "original_url": source_url,
            "local_path": str(save_path),
            "license": "editorial"
        }

        print(f"✅ Saved → {save_path}")

    with open(EDIT_PLAN_PATH, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)

    print("\n🎬 Image fetching complete.")


# ================= ENTRY =================

if __name__ == "__main__":
    process_edit_plan()
