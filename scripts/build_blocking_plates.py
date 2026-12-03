"""Build clean studio and product blocking plates from the established camera layouts."""
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector


FRAGMENTS = Path(__file__).resolve().parents[1] / "fragments"
STUDIO = FRAGMENTS / "04-studio"
PRODUCT = FRAGMENTS / "03-visual"


def load_scene(source):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    for obj in list(scene.objects):
        if obj.type not in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(obj, do_unlink=True)
    scene.render.resolution_x, scene.render.resolution_y = 720, 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.view_settings.view_transform = "Standard"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = True
    shading.show_cavity = True
    shading.cavity_type = "WORLD"
    shading.curvature_ridge_factor = 0.4
    shading.curvature_valley_factor = 0.4
    bpy.context.preferences.filepaths.save_version = 0
    for camera in (obj for obj in scene.objects if obj.type == "CAMERA"):
        camera.data.dof.use_dof = False
    return scene


def gray(name, value):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (value, value, value, 1)
    return material


def box(name, center, dimensions, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = dimensions
    obj.data.materials.append(material)
    return obj


def limb(name, a, b, width, material):
    start, end = Vector(a), Vector(b)
    segment = end - start
    obj = box(name, (start + end) / 2, (width, width, segment.length), material)
    obj.rotation_euler = segment.to_track_quat("Z", "Y").to_euler()


def presenter(name, x, facing, body, head):
    box(f"{name} head", (x, .04, 1.86), (.31, .28, .35), head)
    box(f"{name} neck", (x, .04, 1.67), (.15, .17, .14), head)
    box(f"{name} torso", (x, .03, 1.35), (.48, .35, .58), body)
    for side in (-1, 1):
        hand_z = 1.05 + (.17 if side == facing else 0)
        shoulder = (x + side*.24, .01, 1.49)
        elbow = (x + side*.32, -.20, 1.09)
        hand = (x + side*.20, -.45, hand_z)
        limb(f"{name} upper arm {side}", shoulder, elbow, .124, body)
        limb(f"{name} forearm {side}", elbow, hand, .119, body)
        box(f"{name} hand {side}", hand, (.103, .105, .12), head)


def render(scene, dest, camera):
    scene.camera = camera
    scene.render.filepath = str(dest)
    bpy.ops.render.render(write_still=True)


def studio():
    scene = load_scene(STUDIO / "reference-cut" / "camera-light-rig.blend")
    dest = STUDIO / "blocking"
    dest.mkdir(exist_ok=True)
    wall, floor, desk, laptop = (gray(*item) for item in (
        ("Backdrop gray", .30), ("Floor gray", .23), ("Desk gray", .40), ("Laptop dark", .12)
    ))
    body_a, body_b, head = gray("A body", .24), gray("B body", .34), gray("Head and hands", .62)
    box("Backdrop", (0, 1.45, 2.0), (10, .08, 8), wall)
    box("Floor", (0, 0, -.03), (14, 14, .06), floor)
    box("Desk top", (0, -.44, .95), (2.35, .82, .08), desk)
    box("Desk base", (0, -.43, .44), (2.18, .52, .94), desk)
    box("Laptop base", (0, -.63, 1.01), (.53, .36, .025), laptop)
    screen = box("Laptop screen", (0, -.80, 1.175), (.53, .035, .32), laptop)
    screen.rotation_euler.x = -.17
    presenter("A", -.63, 1, body_a, head)
    presenter("B", .63, -1, body_b, head)

    shots = {
        "camera-a": "A | frontal 42 mm",
        "camera-b": "B | 3/4 close 76 mm",
        "camera-b2": "B2 | reverse close 76 mm",
        "camera-c": "C | desk 48 mm",
    }
    scene.camera = bpy.data.objects[shots["camera-a"]]
    scene.camera.location.y -= .24
    aim = Vector((0, 0, 1.40)) - scene.camera.location
    scene.camera.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
    active = bpy.context.object
    if active:
        active.select_set(False)
    scene.render.filepath = "//camera-a.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest / "studio-blocking.blend"))
    for filename, cam in shots.items():
        render(scene, dest / f"{filename}.png", bpy.data.objects[cam])


def faceted_band(material):
    vertices = []
    section = ((-.075,-.105), (.075,-.105), (.075,.105), (-.075,.105))
    count = 10
    for index in range(count + 1):
        angle = pi*index/count
        c, s = cos(angle), sin(angle)
        for radius, y in section:
            vertices.append(((.92 + radius)*c, y, 1.20 + (1.00 + radius)*s))
    faces = [(3,2,1,0)]
    for index in range(count):
        first = 4*index
        for side in range(4):
            a, b = first+side, first+(side+1)%4
            faces.append((a,b,b+4,a+4))
    faces.append((40,41,42,43))
    mesh = bpy.data.meshes.new("Faceted band")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Faceted band", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)


def product():
    scene = load_scene(PRODUCT / "headphones.blend")
    dest = PRODUCT / "blocking"
    dest.mkdir(exist_ok=True)
    shell, band, stage = gray("Ear cups", .29), gray("Band", .58), gray("Stage", .34)
    faceted_band(band)
    for side in (-1, 1):
        box(f"Ear cup {side}", (side*.90, 0, .855), (.39,.54,.62), shell)
        box(f"Block yoke {side}", (side*.92, 0, 1.15), (.15,.20,.23), band)
    box("Ground plane", (0, 0, .493), (200, 200, .08), stage)

    hero = scene.camera
    hero.name = "Wide product layout"
    macro = hero.copy()
    macro.data = hero.data.copy()
    macro.name = "Macro product layout"
    macro.location = (1.72, -3.65, 1.48)
    macro.rotation_euler = (Vector((.70, 0, .88)) - macro.location).to_track_quat("-Z", "Y").to_euler()
    macro.data.ortho_scale = 1.95
    scene.collection.objects.link(macro)
    scene.render.filepath = "//hero.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest / "headphones-blocking.blend"))
    render(scene, dest / "hero.png", hero)
    render(scene, dest / "macro.png", macro)


studio()
product()
