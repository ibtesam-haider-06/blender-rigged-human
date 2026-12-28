import bpy, math
from mathutils import Vector

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

parts = []

def seg(a, b, r1, r2=None, name="part"):
    """Tapered cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, radius2=r2 if r2 else r1,
                                    depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.name = name
    parts.append(o)

def ball(loc, r, scale=(1, 1, 1), name="ball"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.name = name
    parts.append(o)

# Torso / head
ball((0, 0, 0.98), 0.17, (1.0, 0.7, 0.8), "pelvis")
seg((0, 0, 1.0), (0, 0, 1.25), 0.14, 0.15, "belly")
ball((0, 0, 1.33), 0.19, (1.0, 0.65, 0.85), "chest")
seg((0, 0, 1.45), (0, 0, 1.58), 0.05, 0.045, "neck")
ball((0, 0, 1.70), 0.11, (0.85, 0.95, 1.1), "head")

for s in (1, -1):
    # arms (T-pose)
    ball((s * 0.20, 0, 1.43), 0.065, name="shoulder")
    seg((s * 0.20, 0, 1.43), (s * 0.48, 0, 1.43), 0.055, 0.045, "upperarm")
    ball((s * 0.48, 0, 1.43), 0.045, name="elbow")
    seg((s * 0.48, 0, 1.43), (s * 0.74, 0, 1.43), 0.045, 0.035, "forearm")
    ball((s * 0.80, 0, 1.43), 0.05, (1.3, 0.5, 0.9), "hand")
    # legs
    seg((s * 0.09, 0, 0.95), (s * 0.10, 0, 0.52), 0.085, 0.06, "thigh")
    ball((s * 0.10, 0, 0.52), 0.06, name="knee")
    seg((s * 0.10, 0, 0.52), (s * 0.10, 0, 0.09), 0.06, 0.04, "shin")
    ball((s * 0.10, -0.05, 0.05), 0.05, (0.9, 2.2, 0.8), "foot")

# Join into one mesh and remesh for clean, watertight topology
bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.join()
body = bpy.context.object
body.name = "Body"
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
rm = body.modifiers.new("Remesh", 'REMESH')
rm.mode = 'VOXEL'
rm.voxel_size = 0.012
bpy.ops.object.modifier_apply(modifier=rm.name)
sm = body.modifiers.new("Smooth", 'SMOOTH')
sm.iterations = 8
sm.factor = 0.6
bpy.ops.object.modifier_apply(modifier=sm.name)
bpy.ops.object.shade_smooth()

mat = bpy.data.materials.new("Skin")
mat.diffuse_color = (0.85, 0.62, 0.5, 1)
if mat.node_tree:
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.85, 0.62, 0.5, 1)
body.data.materials.append(mat)

# Armature
bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
arm = bpy.context.object
arm.name = "Armature"
eb = arm.data.edit_bones
eb.remove(eb[0])

def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    return b

bone("hips", (0, 0, 0.95), (0, 0, 1.10))
bone("spine", (0, 0, 1.10), (0, 0, 1.30), "hips", True)
bone("chest", (0, 0, 1.30), (0, 0, 1.45), "spine", True)
bone("neck", (0, 0, 1.45), (0, 0, 1.58), "chest", True)
bone("head", (0, 0, 1.58), (0, 0, 1.82), "neck", True)
for s, side in ((1, "L"), (-1, "R")):
    bone(f"shoulder.{side}", (s * 0.04, 0, 1.43), (s * 0.20, 0, 1.43), "chest")
    bone(f"upper_arm.{side}", (s * 0.20, 0, 1.43), (s * 0.48, 0, 1.43), f"shoulder.{side}", True)
    bone(f"forearm.{side}", (s * 0.48, 0, 1.43), (s * 0.74, 0, 1.43), f"upper_arm.{side}", True)
    bone(f"hand.{side}", (s * 0.74, 0, 1.43), (s * 0.86, 0, 1.43), f"forearm.{side}", True)
    bone(f"thigh.{side}", (s * 0.09, 0, 0.95), (s * 0.10, 0, 0.52), "hips")
    bone(f"shin.{side}", (s * 0.10, 0, 0.52), (s * 0.10, 0, 0.09), f"thigh.{side}", True)
    bone(f"foot.{side}", (s * 0.10, 0, 0.09), (s * 0.10, -0.15, 0.03), f"shin.{side}", True)
bpy.ops.object.mode_set(mode='OBJECT')
arm.show_in_front = True

# Skin the body to the armature with automatic weights
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Camera + light for convenience
bpy.ops.object.light_add(type='SUN', location=(2, -3, 4))
bpy.ops.object.camera_add(location=(0, -5, 1.1), rotation=(math.radians(90), 0, 0))
bpy.context.scene.camera = bpy.context.object

import sys
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
