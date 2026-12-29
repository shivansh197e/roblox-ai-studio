import bpy
import math
import os
import sys

RIG_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(RIG_DIR)
sys.path.insert(0, PROJECT_ROOT)
from blender.rig_kit import spawn_character, set_pose


FACE_DIR = os.path.join(PROJECT_ROOT, "assets", "faces")
_IMAGE_CACHE = {}


def _face_mat(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nodes = nt.nodes
    links = nt.links

    for n in list(nodes):
        nodes.remove(n)

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Alpha"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0

    tex = nodes.new("ShaderNodeTexImage")
    tex.location = (-300, 0)
    tex.interpolation = "Closest"

    trans = nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (0, 160)

    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (200, 160)

    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    links.new(trans.outputs["BSDF"], mix.inputs[1])
    links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])

    # EEVEE alpha blend on the Material (not the Object)
    try:
        m.blend_method = 'BLENDED'
    except Exception:
        pass
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass

    return m


def apply_face(face_plate_obj, expression_name):
    png_path = os.path.join(FACE_DIR, expression_name + ".png")
    if not os.path.exists(png_path):
        raise FileNotFoundError("Face PNG not found: " + png_path)

    img = _IMAGE_CACHE.get(png_path)
    if img is None:
        img = bpy.data.images.load(png_path, check_existing=True)
        _IMAGE_CACHE[png_path] = img

    mat = None
    for m in face_plate_obj.data.materials:
        if any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            mat = m
            break
    if mat is None:
        mat = _face_mat("FacePlate_" + expression_name)
        face_plate_obj.data.materials.clear()
        face_plate_obj.data.materials.append(mat)

    nt = mat.node_tree
    tex_node = None
    for n in nt.nodes:
        if n.type == "TEX_IMAGE":
            tex_node = n
            break
    tex_node.image = img

    # Blend method + no shadows on the Object
    try:
        face_plate_obj.visible_shadow = False
    except Exception:
        pass
    try:
        face_plate_obj.surface_render_method = "BLENDED"
    except Exception:
        pass

    return mat


def keyframe_face_swap(face_plate_obj, swaps_list):
    swap_map = {str(f): e for f, e in swaps_list}
    face_plate_obj["face_swaps"] = str(swap_map)

    face_plate_obj.animation_data_clear()
    action = bpy.data.actions.new(name="FaceSwap_" + face_plate_obj.name)
    action.use_fake_user = True

    if face_plate_obj.animation_data is None:
        face_plate_obj.animation_data_create()
    face_plate_obj.animation_data.action = action

    try:
        ad = face_plate_obj.animation_data
        from bpy_extras import anim_utils
        bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        if bag is not None:
            fc = bag.fcurves.fcurve_ensure_for_datablock(face_plate_obj, '["face_swap_frame"]', index=0)
            fc.keyframe_points.add(len(swaps_list))
            for i, (frame, expr) in enumerate(swaps_list):
                kp = fc.keyframe_points[i]
                kp.co = (frame, float(i))
                kp.interpolation = "CONSTANT"
    except Exception:
        pass

    def _swap_handler(scene):
        cur = scene.frame_current
        applicable = None
        applicable_frame = -1
        for frame, expr in swaps_list:
            if frame <= cur and frame > applicable_frame:
                applicable = expr
                applicable_frame = frame
        if applicable:
            apply_face(face_plate_obj, applicable)

    if _swap_handler not in bpy.app.handlers.frame_change_pre:
        bpy.app.handlers.frame_change_pre.append(_swap_handler)

    scene = bpy.context.scene
    scene.frame_set(1)
    _swap_handler(scene)


def _setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.1, 0.12, 0.16, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("Ground")
    gbsdf = gmat.node_tree.nodes["Principled BSDF"]
    gbsdf.inputs["Base Color"].default_value = (0.08, 0.09, 0.12, 1.0)
    gbsdf.inputs["Specular IOR Level"].default_value = 0.45
    gbsdf.inputs["Roughness"].default_value = 0.8
    ground.data.materials.append(gmat)

    bpy.ops.object.light_add(type="AREA", location=(4, -4, 5))
    key = bpy.context.active_object
    key.data.energy = 300
    key.data.use_shadow = True

    bpy.ops.object.light_add(type="AREA", location=(-4, -4, 4))
    fill = bpy.context.active_object
    fill.data.energy = 120
    fill.data.use_shadow = False

    bpy.ops.object.camera_add(location=(0, -5.2, 2.2), rotation=(math.radians(78), 0, 0))
    scene.camera = bpy.context.active_object

    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join("episodes", "ep01_pilot"), exist_ok=True)

    scene = _setup_scene()

    hero = spawn_character("Hero", location=(-0.9, 0, 0), yaw_deg=20,
                           shirt_color=(0.12, 0.35, 0.85, 1),
                           pants_color=(0.15, 0.16, 0.20, 1),
                           hair_color=(0.08, 0.08, 0.10, 1),
                           has_crown=True)
    rival = spawn_character("Rival", location=(0.9, 0, 0), yaw_deg=-20,
                            shirt_color=(0.55, 0.05, 0.05, 1),
                            pants_color=(0.05, 0.05, 0.08, 1),
                            hair_color=(0.15, 0.15, 0.18, 1),
                            has_crown=False)

    set_pose(hero["armature"], {"head": (0, 5, 5), "torso": (0, 0, 8)})
    set_pose(rival["armature"], {"head": (0, -5, -5), "torso": (0, 0, -8)})

    apply_face(hero["face"], "battle_focus")
    apply_face(rival["face"], "evil_grin")

    keyframe_face_swap(hero["face"], [(1, "battle_focus"), (25, "shock"), (50, "battle_focus")])
    keyframe_face_swap(rival["face"], [(1, "evil_grin"), (25, "rage"), (50, "evil_grin")])

    out_path = os.path.abspath(os.path.join("episodes", "ep01_pilot", "face_test.png"))
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("FACE_TEST_SUCCESS:", out_path)
