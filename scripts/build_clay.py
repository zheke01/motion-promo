"""Build and render the two editable Blender scenes used by the rough cut."""
from math import pi, cos, sin
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parent.parent
FRAGMENTS = ROOT / "fragments"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, rgb, roughness=0.65):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def rounded_box(name, position, size, mat, radius):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new("Soft edges", "BEVEL")
    bevel.width = radius
    bevel.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj.data.materials.append(mat)
    return obj


def band(name, mat, radius, tube):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 12
    curve.bevel_depth = tube
    curve.bevel_resolution = 4
    path = curve.splines.new("POLY")
    path.points.add(64)
    for index, point in enumerate(path.points):
        angle = pi * index / 64
        point.co = (radius * cos(angle), 0, 1.18 + 1.08 * sin(angle), 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    return obj


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def camera(position, target, scale):
    bpy.ops.object.camera_add(location=position)
    cam = bpy.context.object
    cam.name = "Blockout camera"
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def light(name, position, energy, size, target=(0, 0, 1)):
    bpy.ops.object.light_add(type="AREA", location=position)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy, lamp.data.shape, lamp.data.size = energy, "DISK", size
    look_at(lamp, target)


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.world = bpy.data.worlds.new("Neutral ambient")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.38, .42, .42, 1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .28
    scene.view_settings.view_transform = "AgX"
    bpy.context.preferences.filepaths.save_version = 0


def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def build_product():
    clear_scene()
    setup_render()
    base = FRAGMENTS / "03-visual"
    body = material("Slate shell", (.12, .17, .17))
    edge = material("Pearl arch", (.56, .62, .57), .43)
    pad = material("Foam cushion", (.041, .061, .060))
    lime = material("Lime insert", (.56, .76, .055))
    product = [band("Arch", edge, .94, .074)]
    for sign, label in [(-1, "L"), (1, "R")]:
        product.extend([
            rounded_box(f"{label} yoke", (sign*.94, 0, 1.08), (.13, .18, .47), edge, .054),
            rounded_box(f"{label} cup", (sign*.90, 0, .86), (.54, .59, .69), body, .14),
            rounded_box(f"{label} cushion", (sign*.70, 0, .86), (.17, .54, .62), pad, .08),
            rounded_box(f"{label} accent", (sign*1.045, -.302, .86), (.055, .016, .21), lime, .008),
        ])

    bpy.ops.object.select_all(action="DESELECT")
    for item in product:
        item.select_set(True)
    bpy.context.view_layer.objects.active = product[0]
    bpy.ops.export_scene.gltf(
        filepath=str(base / "headphones.glb"),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
    )

    rounded_box("Matte sweep", (0, 0, .36), (200, 200, .12), material("Stage", (.061, .088, .092)), .02)
    light("Large softbox", (-3.5, -4, 5), 600, 4)
    light("Edge softbox", (1.8, 2, 3.5), 570, 2.8)
    cam = camera((2.45, -7, 3.1), (0, 0, 1.25), 4.9)
    bpy.context.scene.render.filepath = "//hero.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(base / "headphones.blend"))
    render(base / "hero.png")
    cam.location = (1.72, -3.65, 1.48)
    look_at(cam, (.70, 0, .88))
    cam.data.ortho_scale = 1.95
    render(base / "macro.png")


def person_proxy(label, x, mat):
    rounded_box(f"{label} torso", (x, 0, 1.23), (.56, .34, .78), mat, .16)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.235, location=(x, 0, 1.86))
    head = bpy.context.object
    head.name = f"{label} featureless head"
    head.scale = (.87, .85, 1.13)
    head.data.materials.append(mat)
    for face in head.data.polygons:
        face.use_smooth = True


def build_studio():
    clear_scene()
    setup_render()
    base = FRAGMENTS / "04-studio"
    gray = material("Gray proxy", (.42, .48, .48))
    dark = material("Dark gray proxy", (.28, .35, .35))
    desk = material("Desk", (.13, .17, .17))
    backdrop = material("Studio background", (.16, .23, .23))
    person_proxy("Person A", -.62, gray)
    person_proxy("Person B", .62, dark)
    rounded_box("Desk top", (0, -.38, .94), (2.32, .70, .095), desk, .04)
    rounded_box("Desk base", (0, -.37, .56), (2.20, .55, .70), desk, .06)
    rounded_box("Backdrop", (0, 1.25, 2.2), (22, .30, 8), backdrop, .04)
    light("Studio key", (-1.5, -3, 4.5), 400, 3.5)
    light("Studio fill", (2, -2, 3.3), 170, 2.5)
    camera((.25, -6, 2.48), (0, 0, 1.34), 5.0)
    bpy.context.scene.render.filepath = "//studio-proxy.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(base / "studio-proxy.blend"))
    render(base / "studio-proxy.png")


build_product()
build_studio()
