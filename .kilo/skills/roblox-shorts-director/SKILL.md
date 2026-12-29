---
name: roblox-shorts-director
description: Direct, script, block, self-check, and render top-tier 2-3 minute Roblox-style 3D story and fighting Shorts in Blender 5.3 EEVEE with voice-synced cuts, 2D face swaps, mocap combat, and procedural VFX.
---

# Roblox Shorts Director Skill (Blender 5.3 EEVEE)

## 1. Script & Viral Pacing Formula
- **0-3s Hook:** Sentence 1 states the entire world rule while Frame 1 visually shows it happening. Zero intro, zero title card. Voice starts at `<= 0.05s`, first SFX lands inside `0.5s`, hook twist lands by `<= 2.5s` with an aerial swoop or 2-3 fast cuts.
- **Length & Speed:** 450-720 words for a 2-3 minute Short (~4.0-4.7 words/sec). Trim silences `> 0.12s`.
- **12-Beat Escalation:**
  1. World rule in 1 line
  2. Visible mechanics
  3. Small vs. huge example
  4. Urban legend
  5. How the town adapts
  6. Narrator's flaw
  7. Close ally + planted detail
  8. High-stakes crisis
  9. Three escalating failed tries (with visible counter/clock)
  10. Last card
  11. High-impact fight / power climax
  12. Twist reversal + 3-12 word dry final line, hard cut (NO "like & subscribe" CTA).

## 2. Camera, Acting & Visual Rules
- **Cut Cadence:** Mean ~1.35s per shot (0.75-2.2s range).
- **3 Golden Rules:**
  1. Cut constantly (never hold a dead static shot).
  2. Keep the speaking/active character on screen with their face visible (cheat blocky heads 25-35 degrees toward the lens).
  3. Nobody stands completely still (apply subtle breathing/weight shift unless intentionally frozen).
- **Dynamic Cameras:** Use recipe cameras (`crash_zoom`, `whip_pan`, `hero_low`, `impact_shake`, `dutch`, `run_follow`) on >= 35% of shots.
- **2D Face Swaps:** Instant stepped swaps 1-2 frames BEFORE the audio cue; scale shock/rage mouths 20-30% larger.

## 3. Top-Tier Fighting Scene Rules
- **Never hand-code stiff martial arts from scratch:** Chain retargeted mocap clips from `assets/actions/` (`dash_forward`, `sword_slash_combo`, `uppercut_launch`, `air_slam`, `block_recoil`, `knockback_slide`, `power_aura_charge`, `dodge_roll`).
- **Every major strike MUST stack 4 layers:**
  1. **Hitstop:** 3-5 frame freeze on exact contact.
  2. **Impact Frame:** 1-frame high-contrast white/inverted flash.
  3. **Camera Jolt:** `impact_shake` + selective motion blur (`0.35-0.5` shutter on strikes/whips only).
  4. **Procedural VFX (`blender/vfx_kit.py`):** Glowing curved slash ribbons, floating weapon arrays, ground shockwave rings, and Kenney CC0 2D spark/explosion sprites.
- **Fight Pacing:** Use snappy 0.7-1.5s action cuts with dramatic low angles and over-the-shoulder clashes.

## 4. Staged Production & Vision Self-Check Loop
1. **Voice First:** Generate `voice.wav` + `words.json` (`scripts/voice_sync.py`) before animating so every cut, face swap, and punch lands on the exact spoken word.
2. **Stills Before Video:** Render 1 still per shot (`--stills`) and inspect every still visually to catch floating feet, hands clipping through props, or blocked cameras. Fix bugs in Python before rendering video.
3. **Two-Pass Render:** Quarter-res preview (`PREVIEW=1`, 4 samples) for approval -> Full `1080x1920` 30fps EEVEE final (`16` samples, max 1-3 shadow lights per shot).
4. **Audio & Captions (`scripts/assemble.py`):** Master to `-14 LUFS` (`<= -1.5 dB` true peak), duck music under voice + 8 dB dip on SFX hits, drop to 0.5-1.0s dead silence before major twists/finishers, and burn 1-3 word bold pop captions at ~65-68% height with bright green/gold active word highlight.
