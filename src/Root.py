import json
from pathlib import Path
from typing import Optional, Tuple

ROOT_DIR = Path("remotion-renderer/src")
EDIT_PLAN_PATH = Path("output/edit_plan.json")

FRAME_WIDTH = 1080
FRAME_HEIGHT = 1920
FPS = 60


def sec_to_frame(sec: float) -> int:
    """Convert seconds to frame number"""
    return int(round(sec * FPS))


def extract_motion_timing(motion: Optional[dict], sentence_start: float, sentence_end: float) -> Tuple[float, float, bool]:
    """
    Extract precise motion timing from motion object.
    Uses start_motion/end_motion if available, falls back to sentence timing.
    Returns (start, end, is_fallback_due_to_duration)
    """
    if not motion:
        return sentence_start, sentence_end, False
    
    # Check if this motion had duration fallback applied
    duration_fallback = motion.get("duration_fallback", False)
    
    # Use precise motion timing if available
    start_motion = motion.get("start_motion")
    end_motion = motion.get("end_motion")
    
    if start_motion is not None and end_motion is not None:
        return start_motion, end_motion, duration_fallback
    
    # Fallback to sentence timing
    return sentence_start, sentence_end, False


def extract_image_timing(image: Optional[dict], sentence_start: float, sentence_end: float) -> Tuple[float, float]:
    """
    Extract precise image timing from image object.
    Uses start_image/end_image if available, falls back to sentence timing.
    """
    if not image:
        return sentence_start, sentence_end
    
    # Use precise image timing if available
    start_image = image.get("start_image")
    end_image = image.get("end_image")
    
    if start_image is not None and end_image is not None:
        return start_image, end_image
    
    # Fallback to sentence timing
    return sentence_start, sentence_end


def extract_image_props(
    image: Optional[dict],
) -> Tuple[Optional[str], Optional[str], Optional[int]]:
    """Extract image properties for rendering"""
    if not image:
        return None, None, None

    image_src = image.get("image_path")
    if image_src:
        image_src = image_src.replace("\\", "/")

    position = image.get("position", "background")
    cover_height = image.get("cover", {}).get("height", FRAME_HEIGHT)

    return image_src, position, int(cover_height)


def generate_root_file(edit_plan: list) -> str:
    """Generate the Root.tsx file with precise motion/image timing and duration fallback support"""
    lines = [
        'import React from "react";',
        'import { Composition, Sequence, Audio, Video, staticFile, useCurrentFrame, spring, interpolate, Easing } from "remotion";',
        'import { DynamicLayoutScene } from "./DynamicLayoutScene";',
        "",
        "/**",
        " * AUTO-GENERATED FILE",
        " * DO NOT EDIT MANUALLY",
        " * ",
        " * Speaker is GLOBAL and continuous",
        " * Motion/Image timing uses word-level precision (start_motion/end_motion)",
        " * Minimum 1.5s duration rule enforced - short motions use full sentence",
        " */",
        "",
    ]

    # --------------------------------------------------
    # Scene imports
    # --------------------------------------------------
    seen = set()
    for block in edit_plan:
        render = block.get("render")
        if not render:
            continue

        component = render["component"]
        file = render["file"].replace(".tsx", "").replace(".ts", "")

        if component in seen:
            continue

        seen.add(component)
        lines.append(f'import {component} from "./scenes/{file}";')

    lines.append("")

    # --------------------------------------------------
    # Build Layout Map (ONLY visual scenes)
    # --------------------------------------------------
    scene_ranges = []

    for block in edit_plan:
        render = block.get("render")
        motion = block.get("motion")
        image = block.get("image")

        # If no visual element → skip (default fullscreen)
        if not render and not image:
            continue

        sentence_start = block["start"]
        sentence_end = block["end"]

        if motion:
            actual_start, actual_end, _ = extract_motion_timing(
                motion, sentence_start, sentence_end
            )
        elif image:
            actual_start, actual_end = extract_image_timing(
                image, sentence_start, sentence_end
            )
        else:
            actual_start, actual_end = sentence_start, sentence_end

        start_frame = sec_to_frame(actual_start)
        end_frame = sec_to_frame(actual_end)

        cover_height = (
            int(render["height"])
            if render
            else FRAME_HEIGHT
        )

        is_fullscreen = cover_height >= FRAME_HEIGHT

        scene_ranges.append((start_frame, end_frame, is_fullscreen))

    lines.append("const sceneLayoutMap = [")

    for start, end, fullscreen in scene_ranges:
        lines.append(
            f"  {{ start: {start}, end: {end}, fullScreen: {str(fullscreen).lower()} }},"
        )

    lines.append("];\n")

    # --------------------------------------------------
    # Speaker layer with smooth half-screen/full-screen transitions
    # --------------------------------------------------
    lines.extend([
        "const SpeakerLayer: React.FC = () => {",
        "  const frame = useCurrentFrame();",
        "",
        "  // Find current scene layout",
        "  let currentFullScreen = true; // Default to fullscreen",
        "  let nextChangeFrame = Infinity;",
        "",
        "  for (let i = 0; i < sceneLayoutMap.length; i++) {",
        "    const scene = sceneLayoutMap[i];",
        "    if (frame >= scene.start && frame < scene.end) {",
        "      currentFullScreen = scene.fullScreen;",
        "      // Find when the next change happens",
        "      for (let j = i + 1; j < sceneLayoutMap.length; j++) {",
        "        if (sceneLayoutMap[j].fullScreen !== currentFullScreen) {",
        "          nextChangeFrame = sceneLayoutMap[j].start;",
        "          break;",
        "        }",
        "      }",
        "      break;",
        "    }",
        "  }",
        "",
        "  // Calculate target position based on current layout",
        "  const targetTop = currentFullScreen ? 0 : 450;",
        "",
        "  // Find when the last change happened to start animation from correct position",
        "  let lastChangeFrame = 0;",
        "  let lastTargetTop = targetTop;",
        "",
        "  for (let i = 0; i < sceneLayoutMap.length; i++) {",
        "    const scene = sceneLayoutMap[i];",
        "    if (scene.start <= frame) {",
        "      if (i > 0) {",
        "        const prevScene = sceneLayoutMap[i - 1];",
        "        if (prevScene.fullScreen !== scene.fullScreen) {",
        "          lastChangeFrame = scene.start;",
        "          lastTargetTop = prevScene.fullScreen ? 0 : 450;",
        "        }",
        "      }",
        "    }",
        "  }",
        "",
        "  // If we're at the start or no change detected, use current target",
        "  if (lastChangeFrame === 0) {",
        "    lastChangeFrame = Math.max(0, frame - 30); // Start animation a bit earlier for first scene",
        "    lastTargetTop = targetTop;",
        "  }",
        "",
        "  // Calculate animation progress (30 frames = 0.5 seconds at 60fps)",
        "  const animationStart = lastChangeFrame;",
        "  const animationEnd = lastChangeFrame + 30;",
        "",
        "  let animatedTop;",
        "",
        "  if (frame < animationStart) {",
        "    animatedTop = lastTargetTop;",
        "  } else if (frame > animationEnd) {",
        "    animatedTop = targetTop;",
        "  } else {",
        "    // Smooth spring-like animation using interpolation",
        "    const progress = (frame - animationStart) / 30;",
        "    // Use easeInOut for smooth start and end",
        "    const easedProgress = interpolate(progress, [0, 1], [0, 1], {",
        "      easing: Easing.bezier(0.42, 0, 0.58, 1), // Smooth ease-in-out",
        "    });",
        "    animatedTop = interpolate(easedProgress, [0, 1], [lastTargetTop, targetTop]);",
        "  }",
        "",
        "  return (",
        "    <Video",
        "      src={staticFile('Video.mp4')}",
        "      muted",
        "      style={{",
        "        width: '100%',",
        "        height: '100%',",
        "        objectFit: 'cover',",
        "        position: 'absolute',",
        "        top: animatedTop,",
        "        left: 0,",
        "        zIndex: -1,",
        "        transition: 'top 0.3s ease-in-out', // Fallback smooth transition",
        "      }}",
        "    />",
        "  );",
        "};",
        "",
    ])

    # --------------------------------------------------
    # Timeline
    # --------------------------------------------------
    lines.extend([
        "const Timeline: React.FC = () => (",
        "  <>",
        "    {/* 🔊 GLOBAL AUDIO */}",
        '    <Audio src={staticFile("Video.mp4")} />',
        "",
        "    {/* 🎤 CONTINUOUS SPEAKER */}",
        "    <SpeakerLayer />",
        "",
        "    {/* 🎬 VISUAL SEQUENCES (with precise word-level timing + 1.5s min duration) */}",
    ])

    # --------------------------------------------------
    # Visual sequences with PRECISE TIMING and duration fallback support
    # --------------------------------------------------
    for block in edit_plan:
        render = block.get("render")
        motion = block.get("motion")
        image = block.get("image")

        if not render and not image:
            continue

        sentence_start = block["start"]
        sentence_end = block["end"]
        
        # Determine actual start and end based on motion or image timing
        if motion:
            actual_start, actual_end, duration_fallback = extract_motion_timing(motion, sentence_start, sentence_end)
            timing_source = "motion"
            
            # Check if duration fallback was applied
            if duration_fallback:
                timing_source = "motion (FULL SENTENCE - min duration)"
                
        elif image:
            actual_start, actual_end = extract_image_timing(image, sentence_start, sentence_end)
            timing_source = "image"
            duration_fallback = False
        else:
            actual_start, actual_end = sentence_start, sentence_end
            timing_source = "sentence"
            duration_fallback = False
        
        # Convert to frames
        start_frame = sec_to_frame(actual_start)
        end_frame = sec_to_frame(actual_end)
        duration = max(1, end_frame - start_frame)

        # Extract display properties
        image_src, image_position, image_cover_height = extract_image_props(image)

        cover_height = (
            int(render["height"])
            if render
            else image_cover_height or FRAME_HEIGHT
        )

        position = (
            motion.get("position")
            if motion
            else image_position or "background"
        )

        # Add timing info as comment with duration fallback indication
        motion_target = motion.get("motion_target_text", "") if motion else ""
        image_target = image.get("image_target_text", "") if image else ""
        target_text = motion_target or image_target or "(full sentence)"
        
        fallback_indicator = " ⚡ MIN DURATION ENFORCED" if duration_fallback else ""
        
        lines.append(
            f"    {{/* S{block['sentence_id']}: {timing_source} - '{target_text[:35]}...' "
            f"({actual_start:.2f}s-{actual_end:.2f}s){fallback_indicator} */}}"
        )

        scene_props = ["      <DynamicLayoutScene"]

        if render:
            scene_props.append(f"        Scene={{ {render['component']} }}")

        scene_props.extend([
            f"        coverHeight={{ {cover_height} }}",
            f'        position="{position}"',
            f'        imageSrc="{image_src}"' if image_src else "        imageSrc={null}",
            "      />",
        ])

        lines.extend([
            f"    <Sequence from={{ {start_frame} }} durationInFrames={{ {duration} }}>",
            *scene_props,
            "    </Sequence>",
            "",
        ])

    lines.extend([
        "  </>",
        ");",
        "",
        "export const RemotionRoot: React.FC = () => (",
        "  <>",
    ])

    # --------------------------------------------------
    # Preview compositions (VISUAL ONLY) with PRECISE TIMING
    # --------------------------------------------------
    for block in edit_plan:
        render = block.get("render")
        motion = block.get("motion")
        image = block.get("image")

        if not render and not image:
            continue

        sid = block["sentence_id"]
        sentence_start = block["start"]
        sentence_end = block["end"]

        # Determine actual timing
        if motion:
            actual_start, actual_end, _ = extract_motion_timing(motion, sentence_start, sentence_end)
        elif image:
            actual_start, actual_end = extract_image_timing(image, sentence_start, sentence_end)
        else:
            actual_start, actual_end = sentence_start, sentence_end

        start_frame = sec_to_frame(actual_start)
        end_frame = sec_to_frame(actual_end)
        duration = max(1, end_frame - start_frame)

        image_src, image_position, image_cover_height = extract_image_props(image)

        cover_height = (
            int(render["height"])
            if render
            else image_cover_height or FRAME_HEIGHT
        )

        position = (
            motion.get("position")
            if motion
            else image_position or "background"
        )

        composition_height = (
            FRAME_HEIGHT
            if position == "background" or cover_height >= FRAME_HEIGHT
            else cover_height
        )

        scene_props = ["        <DynamicLayoutScene"]

        if render:
            scene_props.append(f"          Scene={{ {render['component']} }}")

        scene_props.extend([
            f"          coverHeight={{ {cover_height} }}",
            f'          position="{position}"',
            f'          imageSrc="{image_src}"' if image_src else "          imageSrc={null}",
            "        />",
        ])

        lines.extend([
            "    <Composition",
            f'      id="Scene{sid:03d}"',
            "      component={() => (",
            *scene_props,
            "      )}",
            f"      durationInFrames={{ {duration} }}",
            f"      fps={{ {FPS} }}",
            f"      width={{ {FRAME_WIDTH} }}",
            f"      height={{ {composition_height} }}",
            "    />",
            "",
        ])

    # Calculate total video duration from sentence timing (not motion timing)
    total_frames = max(sec_to_frame(b["end"]) for b in edit_plan if "end" in b)

    # --------------------------------------------------
    # Final video composition
    # --------------------------------------------------
    lines.extend([
        "    <Composition",
        '      id="FinalVideo"',
        "      component={Timeline}",
        f"      durationInFrames={{ {total_frames} }}",
        f"      fps={{ {FPS} }}",
        f"      width={{ {FRAME_WIDTH} }}",
        f"      height={{ {FRAME_HEIGHT} }}",
        "    />",
        "  </>",
        ");",
    ])

    return "\n".join(lines)


def main():
    """Main entry point"""
    print("═" * 80)
    print("🎬 GENERATING ROOT.TSX WITH PRECISE TIMING + DURATION FALLBACK")
    print("═" * 80)
    
    print(f"\n📂 Loading edit plan from: {EDIT_PLAN_PATH}")
    
    with EDIT_PLAN_PATH.open("r", encoding="utf-8")as f:
        edit_plan = json.load(f)
    
    print(f"  ✓ Loaded {len(edit_plan)} blocks")
    
    # Analyze timing usage
    motion_with_timing = sum(
        1 for b in edit_plan 
        if b.get("motion") and b["motion"].get("start_motion") is not None
    )
    image_with_timing = sum(
        1 for b in edit_plan 
        if b.get("image") and b["image"].get("start_image") is not None
    )
    duration_fallbacks = sum(
        1 for b in edit_plan 
        if b.get("motion") and b["motion"].get("duration_fallback") == True
    )
    
    print(f"\n📊 Timing Analysis:")
    print(f"  • Motion blocks with precise timing: {motion_with_timing}")
    print(f"  • Image blocks with precise timing: {image_with_timing}")
    print(f"  • Motions with duration fallback: {duration_fallbacks}")
    
    if duration_fallbacks > 0:
        print(f"\n⚡ Duration Fallback Info:")
        print(f"   {duration_fallbacks} motion(s) were too short (< 1.5s)")
        print(f"   These now use full sentence timing for better visibility")
    
    print(f"\n🔧 Generating Root.tsx...")
    root_tsx = generate_root_file(edit_plan)
    
    output_path = ROOT_DIR / "Root.tsx"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(root_tsx, encoding="utf-8")
    
    print(f"  ✓ Generated: {output_path}")
    
    # Show some examples
    print(f"\n🎯 Example Timing (first 3 blocks with motion/image):")
    count = 0
    for block in edit_plan:
        if count >= 3:
            break
        
        motion = block.get("motion")
        image = block.get("image")
        
        if not motion and not image:
            continue
        
        count += 1
        sid = block["sentence_id"]
        sentence_start = block["start"]
        sentence_end = block["end"]
        
        if motion:
            actual_start = motion.get("start_motion", sentence_start)
            actual_end = motion.get("end_motion", sentence_end)
            duration_fallback = motion.get("duration_fallback", False)
            timing_type = "Motion"
            target = motion.get("motion_target_text", "(full sentence)")
        else:
            actual_start = image.get("start_image", sentence_start)
            actual_end = image.get("end_image", sentence_end)
            duration_fallback = False
            timing_type = "Image"
            target = image.get("image_target_text", "(full sentence)")
        
        print(f"\n  Block {sid}: {timing_type}")
        print(f"    Sentence: {sentence_start:.2f}s - {sentence_end:.2f}s")
        print(f"    {timing_type}: {actual_start:.2f}s - {actual_end:.2f}s")
        
        if duration_fallback:
            print(f"    ⚡ Duration fallback applied (was < 1.5s, now using full sentence)")
        elif actual_start != sentence_start:
            print(f"    ✓ Precise timing! (starts {actual_start - sentence_start:.2f}s later)")
    
    print("\n" + "═" * 80)
    print("✅ ROOT.TSX GENERATED SUCCESSFULLY")
    print("═" * 80)
    print(f"📝 File: {output_path}")
    print(f"🎬 Total frames: {max(sec_to_frame(b['end']) for b in edit_plan if 'end' in b)}")
    print("═" * 80)


if __name__ == "__main__":
    main()