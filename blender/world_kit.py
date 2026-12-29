import bpy
import math
import os
import sys

RIG_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(RIG_DIR)
sys.path.insert(0, PROJECT_ROOT)
from blender.rig_kit import spawn_character, set_pose
from blender.face_kit import apply_face
from blender.light_kit import apply_mood


def _mat(name, color, emission=0.0, roughness=0.55, ior=0.45):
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
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Specular IOR Level"].default_value = ior
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _cube(name, size, center, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.rotation_euler = rotation
    bpy.ops.object.shade_smooth_by_angle(angle=0.52)
    o.data.materials.append(mat)
    return o


def _plane(name, size, center, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=center)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = rotation
    bpy.ops.object.shade_smooth_by_angle(angle=0.52)
    o.data.materials.append(mat)
    return o


def build_town_street():
    road = _plane("Road", 30, (0, 0, 0.01), _mat("RoadMat", (0.12, 0.13, 0.16, 1), roughness=0.7))
    sidewalk = _plane("Sidewalk", 32, (0, 0, 0.02), _mat("SidewalkMat", (0.18, 0.18, 0.2, 1), roughness=0.85))

    colors = [
        (0.2, 0.4, 0.9, 1), (0.9, 0.2, 0.2, 1), (0.2, 0.8, 0.4, 1),
        (0.9, 0.8, 0.1, 1), (0.8, 0.3, 0.8, 1), (0.1, 0.6, 0.9, 1),
    ]
    for i in range(6):
        x = -12 + i * 4
        wall = _cube(f"Store_{i}", (3.2, 0.15, 2.5), (x, 1.8, 1.25), _mat(f"Wall{i}Mat", colors[i]))
        win = _cube(f"Window_{i}", (2.6, 0.05, 1.4), (x, 1.9, 1.8), _mat(f"Win{i}Mat", (0.9, 0.9, 1.0, 1), emission=2.0))
        awning = _cube(f"Awning_{i}", (3.4, 0.3, 0.12), (x, 1.7, 2.5), _mat(f"Awning{i}Mat", (0.1, 0.1, 0.12, 1)))
        crate = _cube(f"Crate_{i}", (0.5, 0.5, 0.6), (x + 1.2, 2.2, 0.3), _mat(f"Crate{i}Mat", (0.5, 0.35, 0.2, 1)))

    for i in range(4):
        x = -8 + i * 5
        pole = _cube(f"StreetLight_{i}", (0.08, 0.08, 3.5), (x, -2.2, 1.75), _mat(f"Pole{i}Mat", (0.15, 0.15, 0.18, 1)))
        lamp = _cube(f"Lamp_{i}", (0.25, 0.25, 0.15), (x, -2.2, 3.5), _mat(f"Lamp{i}Mat", (1.0, 0.9, 0.4, 1), emission=3.0))


def build_rooftop_arena():
    floor = _plane("RoofFloor", 40, (0, 0, 10.01), _mat("RoofMat", (0.22, 0.22, 0.24, 1), roughness=0.6))
    parapet = _cube("Parapet", (42, 0.2, 1.2), (0, 0, 10.6), _mat("ParaMat", (0.18, 0.18, 0.2, 1)))

    for i in range(4):
        x = -16 + i * 10
        ac = _cube(f"AC_{i}", (1.2, 0.8, 0.6), (x, 3, 10.6), _mat(f"AC{i}Mat", (0.3, 0.3, 0.35, 1)))

    for i in range(6):
        x = -20 + i * 7
        pillar = _cube(f"SkylinePillar_{i}", (0.7, 0.7, 12), (x, -18, 16), _mat(f"Pillar{i}Mat", (0.15, 0.15, 0.18, 1)))
        glow = _cube(f"PillarGlow_{i}", (0.5, 0.5, 11), (x, -18, 15.5), _mat(f"PGlow{i}Mat", (0.0, 0.8, 1.0, 1), emission=2.0))


def build_dark_alley():
    ground = _plane("AlleyGround", 12, (0, 0, 0.01), _mat("AlleyGroundMat", (0.1, 0.1, 0.12, 1), roughness=0.25))
    wall_l = _cube("AlleyWallL", (0.2, 20, 6), (-6, 0, 3), _mat("WallLMat", (0.18, 0.15, 0.13, 1)))
    wall_r = _cube("AlleyWallR", (0.2, 20, 6), (6, 0, 3), _mat("WallRMat", (0.18, 0.15, 0.13, 1)))
    back = _cube("AlleyBack", (12, 0.2, 6), (0, 10, 3), _mat("BackMat", (0.16, 0.14, 0.12, 1)))

    dumpster = _cube("Dumpster", (1.4, 0.8, 1.0), (-2, 3, 0.5), _mat("DumpMat", (0.25, 0.25, 0.28, 1)))
    neon = _cube("NeonSign", (2.5, 0.1, 0.8), (0, 9.9, 4), _mat("NeonMat", (1.0, 0.0, 0.6, 1), emission=4.0))
    puddle = _plane("Puddle", 2, (2, 2, 0.02), _mat("PuddleMat", (0.05, 0.06, 0.08, 1), roughness=0.05))


def build_boss_throne_room():
    floor = _plane("ThroneFloor", 30, (0, 0, 0.01), _mat("ThroneFloorMat", (0.05, 0.05, 0.07, 1), roughness=0.3))
    trim = _cube("EnergyTrimL", (28, 0.05, 0.05), (0, -14, 0.06), _mat("TrimMat", (0.0, 0.6, 1.0, 1), emission=2.0))
    trim2 = _cube("EnergyTrimR", (28, 0.05, 0.05), (0, 14, 0.06), _mat("Trim2Mat", (0.0, 0.6, 1.0, 1), emission=2.0))

    for i in range(4):
        x = -12 + i * 8
        pillar = _cube(f"ThronePillar_{i}", (1.2, 1.2, 8), (x, 0, 4), _mat(f"TPillar{i}Mat", (0.08, 0.08, 0.1, 1)))

    dais = _cube("Dais", (10, 6, 1.2), (0, 0, 0.6), _mat("DaisMat", (0.1, 0.1, 0.12, 1)))
    throne = _cube("Throne", (2.2, 1.2, 3.5), (0, 3, 1.75), _mat("ThroneMat", (0.15, 0.05, 0.05, 1), emission=0.0))
    throne_glow = _cube("ThroneGlow", (1.8, 0.8, 3.1), (0, 3, 1.75), _mat("TGlowMat", (0.9, 0.1, 0.1, 1), emission=3.0))


def _setup_camera_low_angle():
    bpy.ops.object.camera_add(location=(0, -9, 1.6), rotation=(math.radians(80), 0, 0))
    bpy.context.scene.camera = bpy.context.active_object


if __name__ == "__main__":
    os.makedirs(os.path.join("episodes", "ep01_pilot"), exist_ok=True)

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
        bg.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1.0)
        bg.inputs["Strength"].default_value = 0.4

    build_town_street()
    apply_mood(scene, "NIGHT_NEON")

    hero = spawn_character("Hero", location=(-1.5, 0, 0), yaw_deg=20,
                           shirt_color=(0.12, 0.35, 0.85, 1),
                           pants_color=(0.15, 0.16, 0.20, 1),
                           hair_color=(0.08, 0.08, 0.10, 1),
                           has_crown=True)
    rival = spawn_character("Rival", location=(1.5, 0, 0), yaw_deg=-20,
                            shirt_color=(0.55, 0.05, 0.05, 1),
                            pants_color=(0.05, 0.05, 0.08, 1),
                            hair_color=(0.15, 0.15, 0.18, 1),
                            has_crown=False)

    set_pose(hero["armature"], {"head": (0, 5, 5), "torso": (0, 0, 8), "arm_R": (0, 0, -15)})
    set_pose(rival["armature"], {"head": (0, -5, -5), "torso": (0, 0, -8), "arm_L": (0, 0, 15)})

    apply_face(hero["face"], "battle_focus")
    apply_face(rival["face"], "evil_grin")

    _setup_camera_low_angle()

    out_path = os.path.abspath(os.path.join("episodes", "ep01_pilot", "world_test.png"))
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("WORLD_TEST_SUCCESS:", out_path)
