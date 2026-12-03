"""Add A/B/C location and light marks to the existing editable studio blockout."""
from pathlib import Path

import bpy
from mathutils import Vector


root = Path(__file__).resolve().parents[1]
studio = root / "fragments" / "04-studio"
bpy.ops.wm.open_mainfile(filepath=str(studio / "studio-proxy.blend"))
scene = bpy.context.scene
for obj in list(scene.objects):
    if obj.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(obj, do_unlink=True)


def aim(obj, at):
    obj.rotation_euler = (Vector(at) - obj.location).to_track_quat("-Z", "Y").to_euler()


def camera(name, lens, location, target):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.sensor_fit = "VERTICAL"
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj


def area(name, location, target, power, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.size = power, color, size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    aim(obj, target)


scene.camera = camera("A | frontal 42 mm", 42, (0, -6.0, 1.83), (0, 0, 1.55))
camera("B | 3/4 close 76 mm", 76, (-1.87, -2.90, 1.96), (-.60, 0, 1.82))
camera("B2 | reverse close 76 mm", 76, (2.10, -2.85, 1.94), (.62, 0, 1.79))
camera("C | desk 48 mm", 48, (.84, -3.8, 1.78), (.62, -.03, 1.50))
area("Soft key from camera right", (2.05, -2.4, 3.15), (0,0,1.56), 260, 2.4, (1,.93,.86))
area("Weak neutral fill", (-2.15, -1.8, 2.55), (0,0,1.53), 82, 1.9, (.79,.87,1))
area("Cool wall spill", (1.2,.6,3.1), (0,1.4,1.4), 75, 1.25, (.74,.85,1))
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.fps = 60
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(studio / "reference-cut" / "camera-light-rig.blend"))
