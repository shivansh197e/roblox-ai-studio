import bpy, os, math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 50
scene.render.image_settings.file_format = "PNG"

world = bpy.data.worlds.new("NightWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1.0)
    bg.inputs["Strength"].default_value = 0.6

bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
ground = bpy.context.active_object
gmat = bpy.data.materials.new("GroundMat")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.09, 0.12, 1.0)
ground.data.materials.append(gmat)

bpy.ops.mesh.primitive_cube_add(size=1.4, location=(0, 0, 1.0))
cube = bpy.context.active_object
cmat = bpy.data.materials.new("HeroMat")
cmat.use_nodes = True
bsdf = cmat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.1, 0.5, 1.0, 1.0)
bsdf.inputs["Emission Color"].default_value = (0.1, 0.7, 1.0, 1.0)
bsdf.inputs["Emission Strength"].default_value = 3.0
cube.data.materials.append(cmat)

bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
light = bpy.context.active_object
light.data.energy = 250
light.data.use_shadow = True

bpy.ops.object.camera_add(location=(0, -5.5, 1.8), rotation=(math.radians(82), 0, 0))
scene.camera = bpy.context.active_object

out_path = os.path.abspath(os.path.join("episodes", "ep01_pilot", "smoke_test.png"))
scene.render.filepath = out_path
bpy.ops.render.render(write_still=True)
print("SMOKE_TEST_SUCCESS:", out_path)
