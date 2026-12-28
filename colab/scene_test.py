# Procedural test scene for a GPU render on Colab: neon rings orbiting a glowing core, 9:16.
import bpy, math, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frames = int(argv[0]) if argv else 72
res = int(argv[1]) if len(argv) > 1 else 100

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = res
sc.frame_start, sc.frame_end = 1, frames
sc.render.fps = 24
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"

world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.02, 1)

def emissive(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = strength
    o = n.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m

def glossy(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.15; b.inputs["Metallic"].default_value = 0.6
    return m

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.2))
bpy.context.object.data.materials.append(glossy("Floor", (0.02, 0.02, 0.04)))

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, segments=64, ring_count=32, location=(0, 0, 0))
bpy.ops.object.shade_smooth()
bpy.context.object.data.materials.append(emissive("Core", (1.0, 0.45, 0.05), 2.5))

colors = [(0.03, 0.85, 0.95), (0.55, 0.2, 1.0), (0.9, 0.23, 0.8)]
for i, c in enumerate(colors):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.6 + i * 0.55, minor_radius=0.045, major_segments=128, minor_segments=16)
    ring = bpy.context.object
    ring.data.materials.append(emissive(f"Ring{i}", c, 3.5))
    ring.rotation_euler = (math.radians(60 + i * 25), math.radians(i * 40), 0)
    ring.keyframe_insert("rotation_euler", frame=1)
    ring.rotation_euler.z += math.radians(360 * (1 if i % 2 == 0 else -1))
    ring.keyframe_insert("rotation_euler", frame=frames + 1)
    for fc in ring.animation_data.action.fcurves if hasattr(ring.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

bpy.ops.object.empty_add(location=(0, 0, 0)); pivot = bpy.context.object
bpy.ops.object.camera_add(location=(0, -9.5, 1.2)); cam = bpy.context.object
cam.data.lens = 35
sc.camera = cam
tc = cam.constraints.new("TRACK_TO"); tc.target = pivot; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam.parent = pivot
pivot.keyframe_insert("rotation_euler", frame=1)
pivot.rotation_euler.z = math.radians(90)
pivot.keyframe_insert("rotation_euler", frame=frames + 1)
