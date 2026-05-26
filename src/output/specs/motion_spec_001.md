# Remotion Spec — Entry #1

**Narration:** AI contributes 31 % to the global GDP.

**Original prompt:** An graph which rises from 0 to 31% and it have GDP written at X-axis and at Y-axis it have AI written. the line should be very glowing and the background should have grid lines.

**Duration:** 2.46s (73 frames at 30fps)

**Style:** Data Visualization

---

## Component Overview
**Component Name:** `AIGDPChart`
**Description:** This component renders a high-fidelity data visualization featuring a neon-cyan glowing line graph on a dark technical grid. The visual results in a sleek, cinematic "cyberpunk" aesthetic where a line surges from the origin to a peak of 31%, accompanied by a synchronized digital counter and glowing axis labels.

## Canvas and Setup
- **Dimensions:** 1920x1080
- **Background:** Solid color `#050A0F`
- **Total frames:** 73
- **FPS:** 30
- **Coordinate System:** Origin (0,0) at top-left. Graph bounds: X-axis from 460px to 1460px, Y-axis from 800px down to 200px.

## Visual Layers (back to front)
1.  **Background:** `rect`, 1920x1080, color `#050A0F`.
2.  **Grid Lines:** `SVG Path`, 1000x600px area (centered), stroke `#1A2634`, stroke-width 2px. Grid cells are 100x100px.
3.  **X-Axis Label (GDP):** `Text`, Position (1460, 860), color `#FFFFFF`.
4.  **Y-Axis Label (AI):** `Text`, Position (400, 200), color `#FFFFFF`.
5.  **Data Line:** `SVG Path` (Bezier Curve), starts at (460, 800), control point (960, 800), ends at (1460, 552). Color `#00F2FF`, stroke-width 8px.
6.  **Line Glow:** Duplicate of Data Line with `filter: blur(12px) brightness(1.5)`, stroke-width 12px, color `#00F2FF`.
7.  **Data Point Dot:** `Circle`, radius 12px, Position (1460, 552), color `#00F2FF`, box-shadow `0 0 20px #00F2FF`.
8.  **Hero Percentage:** `Text`, Position (1460, 500), centered horizontally above the data point, color `#00F2FF`.

## Animation Sequence
- **[frames 0 to 15]** `Grid Lines` & `Axis Labels`: opacity from 0 to 1.0. 
  - Easing: `Easing.out(Easing.quad)`
- **[frames 15 to 60]** `Data Line` (strokeDashoffset): from 100% to 0%. 
  - Easing: `Easing.bezier(0.33, 1, 0.68, 1)`
- **[frames 15 to 60]** `Hero Percentage` (numeric value): from 0 to 31.
  - Easing: `Easing.out(Easing.cubic)`
- **[frames 15 to 60]** `Data Point Dot`: position follows the leading edge of the `Data Line` path.
- **[frames 55 to 73]** `Hero Percentage` & `Data Line`: `filter: drop-shadow(0 0 15px #00F2FF)` from 0px spread to 25px spread.
  - Easing: `spring({damping: 12, stiffness: 100, mass: 0.5})`
- **[frames 60 to 73]** `Hero Percentage` (scale): from 1.0 to 1.15.
  - Easing: `spring({damping: 10, stiffness: 120})`

## Typography Details
- **Hero Text (31%):**
  - Font: Inter (or sans-serif), Weight: 900
  - Size: 180px
  - Color: `#00F2FF`
  - Letter-spacing: -4px
- **Axis Labels (AI, GDP):**
  - Font: Inter (or sans-serif), Weight: 700
  - Size: 48px
  - Color: `#FFFFFF`
  - Letter-spacing: 2px

## Hero Frame (Frame 47)
- **Data Line:** Path is 71% drawn (approx. 710px along its length). Current leading tip coordinate is (1170, 712).
- **Hero Percentage:** Number displays "22" with an opacity of 1.0.
- **Glow Effect:** The line has a 12px cyan blur filter applied.
- **Opacity:** All grid lines and axis labels are at 1.0 opacity.
- **Scale:** Hero text "22" is at 1.0 scale (has not yet begun the final spring pop).
- **Positioning:** The Data Point Dot is centered exactly at (1170, 712).

## Implementation Notes
- **Remotion APIs:** Use `useCurrentFrame`, `useVideoConfig`, `interpolate`, and `spring`.
- **Packages:** Use `lucide-react` for any UI icons if needed, but primary rendering should be native `SVG` for the path animation.
- **Path Calculation:** Use the `SVGPathElement.getPointAtLength()` logic or a cubic bezier formula to ensure the Data Point Dot exactly follows the `strokeDashoffset` of the line.
- **Edge Cases:** 
  - Ensure the percentage counter uses `Math.floor()` to prevent decimal flickers.
  - The "31%" string must be concatenated after the interpolation: `${Math.floor(val)}%`.
  - Apply `stroke-linecap: round` and `stroke-linejoin: round` to the SVG path to prevent sharp artifacts during the draw-in.