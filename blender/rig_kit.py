import bpy
import math
import os
from mathutils import Euler, Vector


def _mat(name, color):
    m = bpy.data.materials.new(name)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Specular IOR Level"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.55
    return m


def _bevel(obj, amount=0.04, segments=3):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = amount
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)


def _bone(eb, name, head, tail, parent=None):
    e = eb.new(name)
    e.head = head
    e.tail = tail
    if parent:
        e.parent = parent
    return e


def spawn_character(name, location=(0, 0, 0), yaw_deg=0,
                    skin_color=(0.95, 0.78, 0.62, 1),
                    shirt_color=(0.12, 0.35, 0.85, 1),
                    pants_color=(0.15, 0.16, 0.20, 1),
                    hair_color=(0.08, 0.08, 0.10, 1),
                    has_crown=False):
    yaw = math.radians(yaw_deg)
    loc = Vector(location)

    bpy.ops.object.armature_add(location=loc)
    arm = bpy.context.active_object
    arm.name = name + "_Armature"
    arm.data.name = name + "_ArmatureData"

    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones

    root = _bone(eb, "root", (0, 0, 0), (0, 0, 0.1))
    torso = _bone(eb, "torso", (0, 0, 1.0), (0, 0, 2.0), root)
    head = _bone(eb, "head", (0, 0, 2.0), (0, 0, 2.45), torso)
    arm_L = _bone(eb, "arm_L", (-0.35, 0, 1.92), (-0.7, 0, 1.92), torso)
    arm_R = _bone(eb, "arm_R", (0.35, 0, 1.92), (0.7, 0, 1.92), torso)
    leg_L = _bone(eb, "leg_L", (-0.18, 0, 1.0), (-0.18, 0, 0.0), root)
    leg_R = _bone(eb, "leg_R", (0.18, 0, 1.0), (0.18, 0, 0.0), root)

    bpy.ops.object.mode_set(mode="OBJECT")
    arm.rotation_euler = Euler((0, 0, yaw), 'XYZ')

    def mesh_block(oname, size, center, pbone, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=center)
        o = bpy.context.active_object
        o.name = oname
        o.scale = size
        _bevel(o)
        bpy.ops.object.shade_smooth_by_angle(angle=0.52)
        o.data.materials.append(mat)
        o.parent = arm
        o.parent_type = 'BONE'
        o.parent_bone = pbone
        return o

    skin_mat = _mat(name + "_Skin", skin_color)
    shirt_mat = _mat(name + "_Shirt", shirt_color)
    pants_mat = _mat(name + "_Pants", pants_color)
    hair_mat = _mat(name + "_Hair", hair_color)

    torso_o = mesh_block(name + "_Torso", (0.55, 0.32, 1.0), (0, 0, 1.5), "torso", shirt_mat)
    head_o = mesh_block(name + "_Head", (0.42, 0.42, 0.45), (0, 0, 2.22), "head", skin_mat)
    armL_o = mesh_block(name + "_Arm_L", (0.42, 0.16, 0.16), (-0.52, 0, 1.92), "arm_L", shirt_mat)
    armR_o = mesh_block(name + "_Arm_R", (0.42, 0.16, 0.16), (0.52, 0, 1.92), "arm_R", shirt_mat)
    legL_o = mesh_block(name + "_Leg_L", (0.22, 0.22, 1.0), (-0.18, 0, 0.5), "leg_L", pants_mat)
    legR_o = mesh_block(name + "_Leg_R", (0.22, 0.22, 1.0), (0.18, 0, 0.5), "leg_R", pants_mat)

    bpy.ops.mesh.primitive_plane_add(size=0.5, location=(0, 0.21, 2.22))
    face = bpy.context.active_object
    face.name = name + "_FacePlate"
    face.parent = arm
    face.parent_type = 'BONE'
    face.parent_bone = "head"
    face_mat = _mat(name + "_Face", skin_color)
    face.data.materials.append(face_mat)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")

    hair_parts = []
    for i, (hx, hy, hz, hs, hr) in enumerate([
        (0, 0.24, 2.45, (0.45, 0.45, 0.15), 0),
        (-0.28, 0.05, 2.42, (0.3, 0.3, 0.12), 15),
        (0.28, 0.05, 2.42, (0.3, 0.3, 0.12), -15),
    ]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, hz))
        hp = bpy.context.active_object
        hp.name = name + "_Hair_" + str(i)
        hp.scale = hs
        hp.rotation_euler = Euler((0, 0, math.radians(hr)), 'XYZ')
        _bevel(hp)
        bpy.ops.object.shade_smooth_by_angle(angle=0.52)
        hp.data.materials.append(hair_mat)
        hp.parent = arm
        hp.parent_type = 'BONE'
        hp.parent_bone = "head"
        hair_parts.append(hp)

    crown_o = None
    if has_crown:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.18, 2.52))
        crown_o = bpy.context.active_object
        crown_o.name = name + "_Crown"
        crown_o.scale = (0.5, 0.5, 0.08)
        _bevel(crown_o)
        bpy.ops.object.shade_smooth_by_angle(angle=0.52)
        crown_mat = _mat(name + "_Crown", (1.0, 0.82, 0.15, 1))
        bsdf = crown_mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.85, 0.2, 1)
        bsdf.inputs["Emission Strength"].default_value = 2.0
        crown_o.data.materials.append(crown_mat)
        crown_o.parent = arm
        crown_o.parent_type = 'BONE'
        crown_o.parent_bone = "head"

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.7, 0, 1.92))
    socket = bpy.context.active_object
    socket.name = name + "_RightHandSocket"
    socket.parent = arm
    socket.parent_type = 'BONE'
    socket.parent_bone = "arm_R"

    return {
        "armature": arm,
        "torso": torso_o,
        "head": head_o,
        "arm_L": armL_o,
        "arm_R": armR_o,
        "leg_L": legL_o,
        "leg_R": legR_o,
        "face": face,
        "hair": hair_parts,
        "crown": crown_o,
        "socket": socket,
    }


def set_pose(armature, pose_dict):
    for bone_name, rot in pose_dict.items():
        pb = armature.pose.bones[bone_name]
        pb.rotation_euler = Euler((math.radians(rot[0]), math.radians(rot[1]), math.radians(rot[2])), 'XYZ')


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

    bpy.ops.object.camera_add(location=(0, -7.5, 2.2), rotation=(math.radians(75), 0, 0))
    scene.camera = bpy.context.active_object

    return scene


if __name__ == "__main__":
    os.makedirs(os.path.join("assets", "rigs"), exist_ok=True)
    os.makedirs(os.path.join("episodes", "ep01_pilot"), exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    char = spawn_character("Hero", location=(0, 0, 0), yaw_deg=0,
                           shirt_color=(0.12, 0.35, 0.85, 1),
                           has_crown=True)
    blend_path = os.path.abspath(os.path.join("assets", "rigs", "master_rig.blend"))
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    scene = _setup_scene()

    hero = spawn_character("Hero", location=(-1.2, 0, 0), yaw_deg=15,
                           shirt_color=(0.12, 0.35, 0.85, 1),
                           pants_color=(0.15, 0.16, 0.20, 1),
                           hair_color=(0.08, 0.08, 0.10, 1),
                           has_crown=True)

    rival = spawn_character("Rival", location=(1.2, 0, 0), yaw_deg=-15,
                            shirt_color=(0.55, 0.05, 0.05, 1),
                            pants_color=(0.05, 0.05, 0.08, 1),
                            hair_color=(0.15, 0.15, 0.18, 1),
                            has_crown=False)

    set_pose(rival["armature"], {
        "arm_R": (0, 0, 45),
        "arm_L": (0, 0, -30),
        "leg_L": (10, 0, 5),
        "leg_R": (-10, 0, -5),
        "torso": (0, 0, 10),
        "head": (0, 10, 0),
    })

    set_pose(hero["armature"], {
        "arm_R": (0, 0, -20),
        "arm_L": (0, 0, 15),
        "head": (0, -5, 5),
    })

    out_path = os.path.abspath(os.path.join("episodes", "ep01_pilot", "rig_test.png"))
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RIG_TEST_SUCCESS:", out_path)
