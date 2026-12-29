import bpy
import math


def _add_light(name, loc, energy, color, shadow=False, size=2.0):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.active_object
    light.name = name
    light.data.energy = energy
    light.data.size = size
    c = light.data
    c.color = color[:3]
    c.use_shadow = shadow
    return light


def _clear_lights(scene):
    for obj in list(scene.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)


def _setup_compositor_glow(scene):
    try:
        scene.use_nodes = True
        tree = scene.compositing_node_group
        nodes = tree.nodes
        links = tree.links

        for n in list(nodes):
            nodes.remove(n)

        render_layers = nodes.new("CompositorNodeRLayers")
        render_layers.location = (0, 0)

        glare = nodes.new("CompositorNodeGlare")
        glare.location = (300, 0)
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.size = 4
        glare.threshold = 0.85

        output = nodes.new("NodeGroupOutput")
        output.location = (600, 0)

        links.new(render_layers.outputs["Image"], glare.inputs["Image"])
        links.new(glare.outputs["Image"], output.inputs["Image"])
    except Exception:
        pass


def _apply_color_management():
    try:
        scene = bpy.context.scene
        view = scene.view_settings
        view.view_transform = "AgX"
        try:
            view.look = "AgX - Medium High Contrast"
        except Exception:
            pass
    except Exception:
        pass


def apply_mood(scene, mood="NIGHT_NEON"):
    _clear_lights(scene)
    _setup_compositor_glow(scene)
    _apply_color_management()

    world = scene.world
    nt = world.node_tree
    nodes = nt.nodes
    bg = nodes.get("Background")

    if mood == "DAY":
        if bg:
            bg.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1.0)
            bg.inputs["Strength"].default_value = 0.8
        _add_light("KeySun", (6, -6, 8), 400, (1.0, 0.95, 0.85, 1.0), shadow=True, size=3.0)
        _add_light("FillCool", (-6, -6, 6), 150, (0.7, 0.85, 1.0, 1.0), shadow=False, size=4.0)

    elif mood == "SUNSET":
        if bg:
            bg.inputs["Color"].default_value = (1.0, 0.45, 0.2, 1.0)
            bg.inputs["Strength"].default_value = 0.9
        _add_light("LowSun", (4, -8, 2), 350, (1.0, 0.5, 0.15, 1.0), shadow=True, size=2.5)
        _add_light("PurpleRim", (-4, -4, 5), 200, (0.8, 0.3, 1.0, 1.0), shadow=False, size=3.0)

    elif mood == "NIGHT_NEON":
        if bg:
            bg.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1.0)
            bg.inputs["Strength"].default_value = 0.4
        _add_light("MoonKey", (5, -5, 6), 250, (0.7, 0.85, 1.0, 1.0), shadow=True, size=3.0)
        _add_light("CyanRim", (-5, -4, 4), 180, (0.0, 1.0, 1.0, 1.0), shadow=False, size=3.0)
        _add_light("MagentaRim", (5, 4, 4), 150, (1.0, 0.0, 0.8, 1.0), shadow=False, size=3.0)

    elif mood == "BOSS_DARK":
        if bg:
            bg.inputs["Color"].default_value = (0.01, 0.01, 0.015, 1.0)
            bg.inputs["Strength"].default_value = 0.15
        _add_light("CrimsonKey", (0, -4, 10), 450, (0.9, 0.05, 0.05, 1.0), shadow=True, size=2.0)
        _add_light("GoldRim", (-4, -4, 6), 250, (1.0, 0.8, 0.15, 1.0), shadow=False, size=3.0)

    shadow_count = sum(1 for o in scene.objects if o.type == "LIGHT" and o.data.use_shadow)
    if shadow_count > 2:
        for o in scene.objects:
            if o.type == "LIGHT" and o.data.use_shadow:
                o.data.use_shadow = False
                shadow_count -= 1
                if shadow_count <= 2:
                    break
