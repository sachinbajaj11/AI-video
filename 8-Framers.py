import os
import asyncio
from playwright.async_api import async_playwright

# ================= CONFIG =================

FPS = 30
SPEAKER_FRAMES_DIR = "speaker_frames"
OUTPUT_DIR = "ui_frames"
RENDER_URL = "http://127.0.0.1:8000/output/render/index.html"
VIEWPORT_WIDTH = 1080
VIEWPORT_HEIGHT = 1920

# ================= SETUP =================

os.makedirs(OUTPUT_DIR, exist_ok=True)

speaker_frames = sorted(
    f for f in os.listdir(SPEAKER_FRAMES_DIR)
    if f.lower().endswith(".png")
)

TOTAL_FRAMES = len(speaker_frames)

if TOTAL_FRAMES == 0:
    raise RuntimeError("❌ speaker_frames is empty.")

DURATION = TOTAL_FRAMES / FPS

print(f"[INFO] Rendering {TOTAL_FRAMES} frames @ {FPS} FPS = {DURATION:.2f}s")

# ================= RENDER FUNCTION =================

async def render_ui_frames():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-gpu=false",
                "--enable-webgl",
                "--use-gl=egl",
                "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding",
                "--disable-backgrounding-occluded-windows",
            ]
        )

        page = await browser.new_page(
            viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
            device_scale_factor=1,
        )

        # 🔒 Force deterministic timeline
        await page.add_init_script("""
            window.__FORCE_TIME__ = 0;
        """)

        print("[INFO] Loading renderer...")
        await page.goto(RENDER_URL, wait_until="load")
        
        # 🔥 CRITICAL: Wait for initial scene to fully load
        print("[INFO] Waiting for scenes to initialize...")
        await asyncio.sleep(2.5)

        # Warmup - let GSAP initialize properly
        print("[INFO] Warming up animations...")
        for warmup_frame in range(15):
            t = warmup_frame / FPS
            await page.evaluate(f"window.__FORCE_TIME__ = {t}")
            
            # Multiple RAFs to ensure propagation
            await page.evaluate("""
                new Promise(resolve => {
                    requestAnimationFrame(() =>
                        requestAnimationFrame(() =>
                            requestAnimationFrame(resolve)
                        )
                    )
                })
            """)
            
            await asyncio.sleep(0.03)

        # Reset to start
        await page.evaluate("window.__FORCE_TIME__ = 0")
        await asyncio.sleep(0.1)

        print("[INFO] Starting frame render...")

        for frame_index in range(TOTAL_FRAMES):
            t = frame_index / FPS

            # Set time
            await page.evaluate(f"window.__FORCE_TIME__ = {t}")

            # 🔥 CRITICAL: Wait for postMessage to propagate and GSAP to update
            # This is the key to getting correct frames
            await asyncio.sleep(0.08)  # Increased wait time
            
            # Additional RAFs to ensure render is complete
            await page.evaluate("""
                new Promise(resolve => {
                    requestAnimationFrame(() =>
                        requestAnimationFrame(() =>
                            requestAnimationFrame(resolve)
                        )
                    )
                })
            """)

            # Capture
            output_path = os.path.join(OUTPUT_DIR, f"frame_{frame_index:05d}.png")
            await page.screenshot(path=output_path, omit_background=True)

            if frame_index % FPS == 0:
                print(f"[RENDER] {frame_index}/{TOTAL_FRAMES} ({t:.2f}s)")

        print("[DONE] Render complete.")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(render_ui_frames())