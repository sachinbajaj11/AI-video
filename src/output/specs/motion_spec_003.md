# Remotion Spec — Entry #3

**Narration:** First, master AI tools.

**Original prompt:** An paper having written like 1st Master AI tools

**Duration:** 1.40s (42 frames at 30fps)

**Style:** Kinetic Typography

---

## Component Overview
**Component name:** `MasterAIToolsScene`
**Visual Summary:** A high-impact kinetic typography animation featuring a heavy-duty textured paper sheet that slams into a dark void from the bottom-right. The composition uses high-contrast charcoal-on-cream colors. The text "1st MASTER AI TOOLS" is revealed through physical, spring-based scale transitions with physical overshoot, concluding with a macro-lens camera drift that highlights the paper grain.

## Canvas and Setup
- **Dimensions:** 1920x1080
- **Background:** #0D0D0D
- **Total frames:** 42
- **FPS:** 30

## Visual Layers (back to front)
1.  **Background:** Color #0D0D0D, 1920x1080px.
2.  **Film Grain:** Noise texture overlay, 1920x1080px, opacity 0.08, mix-blend-mode: overlay.
3.  **Paper Sheet:** Container div, 1400x800px, color #F4F1EA, position centered (960, 540). Includes a 2px solid border of #E5E2D9 and a box-shadow of `0 40px 100px rgba(0,0,0,0.5)`. Texture is a high-frequency CSS `feTurbulence` SVG filter.
4.  **Text "1st":** Typography layer, position top-left of paper (x: 120, y: 150). 
5.  **Text Group "MASTER AI TOOLS":** Typography layer, position center-bottom of paper (x: 700, y: 550).
6.  **Blue Glow:** Radial gradient #007AFF, 400x400px, opacity 0.15, centered behind the word "AI" during its entrance.

## Animation Sequence
- [frames 0 to 12] element **"Paper Sheet"**: `translateY` from 1200 to 0
- [frames 0 to 12] element **"Paper Sheet"**: `translateX` from 800 to 0
- [frames 0 to 12] element **"Paper Sheet"**: `rotateZ` from 15 to 0
- [frames 0 to 12] element **"Paper Sheet"**: `scale` from 1.8 to 1.0
- [frames 0 to 12] element **"1st"**: `opacity` from 0 to 1
- [frames 13 to 24] element **"MASTER"**: `scale` from 0 to 1
- [frames 18 to 29] element **"AI"**: `scale` from 0 to 1
- [frames 23 to 34] element **"TOOLS"**: `scale` from 0 to 1
- [frames 30 to 42] element **"Camera" (Composition root)**: `scale` from 1.0 to 1.04
- [frames 30 to 42] element **"Paper Sheet"**: `translateX` jitter using `Math.sin(frame) * 0.5`

**Easing Configs:**
- **Paper Slam:** `spring({ frame, fps, damping: 14, stiffness: 120, mass: 1.2 })`
- **Text Pop-Scale:** `spring({ frame: f - delay, fps, damping: 10, stiffness: 200, mass: 0.8 })` (Produces 15% overshoot)
- **Camera Drift:** `interpolate(frame, [30, 42], [1, 1.04], { extrapolateRight: 'clamp' })`

## Typography Details
- **Font family:** 'Inter', system-ui, sans-serif
- **"1st":** 480px, Weight 900 (Black), #1A1A1A, Letter-spacing -15px.
- **"MASTER AI TOOLS":** 160px, Weight 700 (Bold), #1A1A1A, Letter-spacing -2px, Text-transform: uppercase.
- **Accent Highlight:** The word "AI" switches color from #1A1A1A to #007AFF between frames 20 and 25.

## Hero Frame (Frame 27)
- **Paper Sheet:** Fully centered at 960x540. Rotation is 0.
- **"1st":** Fully visible, scale 1.0, opacity 1.0.
- **"MASTER":** Fully visible, scale 1.0.
- **"AI":** Currently at scale 1.12 (in the middle of its 15% overshoot bounce). Color is mid-transition to #007AFF.
- **"TOOLS":** Visible at scale 0.45, opacity 0.6 (entering the frame).
- **Global:** A motion blur of 4px is applied specifically to the "TOOLS" word as it scales up.

## Implementation Notes
- **Remotion APIs:** `spring`, `interpolate`, `AbsoluteFill`, `useCurrentFrame`, `useVideoConfig`.
- **CSS Techniques:** Use `transform-style: preserve-3d` on the container to ensure the initial slam uses `perspective(1000px)`.
- **Packages:** None required; standard Remotion core is sufficient.
- **Edge Cases:** Ensure the "1st" text does not overflow the paper boundaries on smaller viewports; use `clamp` for font sizing or a fixed container width.
- **Texture:** Implement paper texture using a SVG filter: 
  ```html
  <filter id='noise'>
    <feTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch' />
  </filter>
  ```
- **Performance:** Memoize the noise filter SVG to prevent re-renders every frame.