# Roblox AI Studio — Agent Rules (Windows + Blender 5.3)

## Environment Paths
- Blender 5.3 executable: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
- Project Python (3.12): `.\.venv\Scripts\python.exe`
- FFmpeg: `ffmpeg` (available on PATH)
- Hardware: Local Windows PC with RTX 3050 (4GB VRAM) — never spawn more than 1–2 Blender processes at once.

## Strict Git & Workflow Rules
- NEVER run `git commit` or `git push` automatically unless explicitly instructed.
- Update `CHANGELOG.md` whenever a milestone version is completed.
- NEVER try to generate a full episode in one prompt. Always follow the staged workflow:
  1. Cast lineup still check
  2. Environment / lighting still check
  3. First 5–10 seconds test stills + visual self-check (fix clipping/floating/framing)
  4. Full episode shot scripts + preview render + final render

## Non-Negotiable Blender 5.3 Python API Guardrails
1. **Always pass `--python-exit-code 1`** when running headless Blender (`blender -b --factory-startup --python-exit-code 1 -P script.py`). Without it, crashing scripts silently exit with code 0.
2. **EEVEE Engine Name:** Use `scene.render.engine = "BLENDER_EEVEE"` (NEVER `"BLENDER_EEVEE_NEXT"`).
3. **Animation / FCurves (5.0+):** `Action.fcurves` was removed. Use channelbags via `bpy_extras.anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves` and create curves with `action.fcurve_ensure_for_datablock(obj, data_path, index=i)`.
4. **Compositor (5.0–5.3):** Use `scene.compositing_node_group` (not `scene.node_tree`) and `NodeGroupOutput` (not `CompositorNodeComposite`).
5. **FFmpeg Video Output:** Always set `scene.render.image_settings.media_type = "VIDEO"` BEFORE setting `file_format = "FFMPEG"`.
6. **EEVEE Shadow Flicker Fix:** Cap shadow-casting lights at **1–3 per shot** (`light.use_shadow = True`). Disable shadows on glass/VFX meshes; use `surface_render_method = "BLENDED"` with low alpha for glass instead of transmission.
7. **Principled BSDF Sockets:** Use `"Specular IOR Level"`, `"Emission Color"`, `"Subsurface Weight"`, `"Transmission Weight"`, `"Coat Weight"`, `"Sheen Weight"`.
8. **Smooth Shading:** `mesh.use_auto_smooth` was removed; use `bpy.ops.object.shade_smooth_by_angle(angle=0.52)`.
9. **Render Hygiene:** Build one clean scene per shot; downscale heavy textures (`1024px` max, `2048px` for faces); default output is `1080x1920` vertical at 30 fps (`16` EEVEE samples for final, `4` samples at `25%` resolution for previews).
