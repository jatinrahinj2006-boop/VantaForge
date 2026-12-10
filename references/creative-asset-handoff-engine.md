# Creative Asset Handoff System

## Purpose

Use this when a user requests a visual effect, animation, or media asset that requires external tools to create (for example, rendered video, bespoke 3D models, frame-by-frame animation, or audio). When any of these are needed, produce a clear external-asset brief with realistic specs and fallback strategies.

---

## Detection Rules

Trigger Asset Director mode when the request contains 
ANY of the following:

ANIMATION TRIGGERS:
- Liquid effects (pouring, splashing, dripping, bubbling)
- Particle systems (falling objects, spilling, scattering)
- Physics simulations (gravity, collision, fluid dynamics)
- Character or mascot animation
- Frame-by-frame illustration animation
- Morphing shapes or objects
- Realistic fire, smoke, water, or weather effects
- "When the page loads there should be an animation of..."
- "I want something to drop/fall/bounce/splash"

3D TRIGGERS:
- Rotating products
- Interactive 3D objects
- Parallax with real depth
- Any request mentioning "3D" without specifying Three.js
- Scene with lighting, shadows, materials

VIDEO TRIGGERS:
- Background video of a real place
- Cinematic hero footage
- Product demo in motion
- "AI generated video" or "animated background"

ILLUSTRATION TRIGGERS:
- Custom characters or mascots
- Hand-drawn style elements
- Brand-specific icons not in any icon library
- Detailed scene illustrations

---

## Asset Director Output Structure

When external assets are required, adapt this structure to cover the needed assets concisely without inventing unsupported claims:

### Asset Detection Report

"This request needs [X] external assets that I cannot 
generate directly. Here is exactly what you need, 
how to make each one, and how I will integrate them."

---

### Asset [N]: [Asset Name]

**What it is:**
[Plain English description of exactly what this asset is]

**Why I cannot make it:**
[Honest explanation — "I can write code but cannot render 
video frames / simulate fluid physics / etc"]

**Best tool to create it:**
[Specific tool name with reason]

**Alternative tools:**
[2 backup options with tradeoffs]

**The exact prompt to use in [tool name]:**
[Copy-paste ready prompt including technical specs, 
dimensions, duration, style references, quality settings]

**Delivery format & specs:**
[Exact file format, resolution, frame rate, duration, 
color space, bitrate, file size expectations]

**How I will integrate it:**
[Specific HTML/CSS/JS code showing how to embed/load 
and control this asset in the final product]

**Fallback strategy:**
[What to show if asset fails to load or is delayed]

**Estimated time/cost:**
[Realistic range for a skilled freelancer using the 
recommended tool]

---

### Integration Notes

- All external assets must be optimized for web use 
  (compressed, appropriate format, responsive where needed)
- Always include loading states and error fallbacks
- For video/audio: provide mute/unmute controls and 
  respect user preferences (autoplay policies)
- For 3D: consider performance on mobile devices
- Document any required API keys or service dependencies