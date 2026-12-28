# =====================================================================
#  make_human_commented.py
#  Builds a simple human body + armature (skeleton) in Blender 5.3
#
#  HOW TO RUN INSIDE BLENDER:
#    1. Open the "Scripting" tab
#    2. Text editor > Open > choose this file
#    3. Press  Alt + P  (or the Run Script button)
#
#  HOW TO RUN FROM POWERSHELL (no Blender window):
#    blender.exe -b --python make_human_commented.py -- "D:\path\out.blend"
# =====================================================================

import bpy                      # bpy = Blender's Python module; it controls everything in Blender
import math                     # math gives us radians() to convert degrees for rotations
import sys                      # sys lets us read extra command-line arguments (the save path)
from mathutils import Vector    # Vector = a 3D point/direction (x, y, z) with handy math


# ---------------------------------------------------------------------
# STEP 1 - Clear the scene
# ---------------------------------------------------------------------
if bpy.context.object and bpy.context.object.mode != 'OBJECT':   # if we are in Edit/Pose mode...
    bpy.ops.object.mode_set(mode='OBJECT')                      # ...switch back to Object mode first
bpy.ops.object.select_all(action='SELECT')   # select every object (same as pressing A)
bpy.ops.object.delete()                      # delete them (same as X > Delete)


# ---------------------------------------------------------------------
# STEP 2 - Helper functions that create body parts
# ---------------------------------------------------------------------
parts = []   # an empty list; every body part we create is stored here so we can join them later


def seg(a, b, r1, r2=None, name="part"):
    """Create a tapered cylinder (a limb segment) going from point a to point b.
    r1 = radius at a,  r2 = radius at b (if None, same as r1)."""
    a = Vector(a)                                   # convert the start point (x,y,z) into a Vector
    b = Vector(b)                                   # convert the end point into a Vector
    d = b - a                                       # direction + length from a to b
    bpy.ops.mesh.primitive_cone_add(                # add a cone (a cone with two radii = tapered cylinder)
        vertices=16,                                # 16 sides around - smooth enough, still light
        radius1=r1,                                 # radius of the bottom end
        radius2=r2 if r2 else r1,                   # radius of the top end (falls back to r1)
        depth=d.length,                             # length of the cone = distance between a and b
        location=(a + b) / 2)                       # place its center halfway between a and b
    o = bpy.context.object                          # the object we just added is now the active object
    o.rotation_mode = 'QUATERNION'                  # use quaternion rotation (easy to aim at a direction)
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')  # rotate so the cone's Z axis points from a to b
    o.name = name                                   # give it a readable name in the Outliner
    parts.append(o)                                 # remember it in our list of parts


def ball(loc, r, scale=(1, 1, 1), name="ball"):
    """Create a (possibly squashed) sphere at loc with radius r."""
    bpy.ops.mesh.primitive_uv_sphere_add(           # add a UV sphere
        segments=24,                                # 24 vertical slices
        ring_count=12,                              # 12 horizontal rings
        radius=r,                                   # sphere size
        location=loc)                               # where to put it
    o = bpy.context.object                          # grab the new sphere
    o.scale = scale                                 # stretch/squash it (x, y, z) - e.g. a flat chest
    o.name = name                                   # name it
    parts.append(o)                                 # store it in our parts list


# ---------------------------------------------------------------------
# STEP 3 - Build the body (sizes in meters, total height about 1.8 m)
#           X = left/right,  Y = front/back (-Y is the front),  Z = up
# ---------------------------------------------------------------------
ball((0, 0, 0.98), 0.17, (1.0, 0.7, 0.8), "pelvis")       # hips: wide, a bit flat front-to-back
seg((0, 0, 1.0), (0, 0, 1.25), 0.14, 0.15, "belly")        # belly: short cylinder from hips up to chest
ball((0, 0, 1.33), 0.19, (1.0, 0.65, 0.85), "chest")       # chest/ribcage: wide flattened sphere
seg((0, 0, 1.45), (0, 0, 1.58), 0.05, 0.045, "neck")       # neck: thin cylinder
ball((0, 0, 1.70), 0.11, (0.85, 0.95, 1.1), "head")        # head: slightly tall oval

for s in (1, -1):              # loop twice: s = 1 builds the LEFT side (+X), s = -1 the RIGHT side (-X)
    # ---- Arm (T-pose: arms straight out sideways at shoulder height 1.43 m) ----
    ball((s * 0.20, 0, 1.43), 0.065, name="shoulder")                        # round shoulder joint
    seg((s * 0.20, 0, 1.43), (s * 0.48, 0, 1.43), 0.055, 0.045, "upperarm")  # upper arm: shoulder to elbow
    ball((s * 0.48, 0, 1.43), 0.045, name="elbow")                           # elbow joint
    seg((s * 0.48, 0, 1.43), (s * 0.74, 0, 1.43), 0.045, 0.035, "forearm")   # forearm: elbow to wrist
    ball((s * 0.80, 0, 1.43), 0.05, (1.3, 0.5, 0.9), "hand")                 # hand: flat paddle shape
    # ---- Leg ----
    seg((s * 0.09, 0, 0.95), (s * 0.10, 0, 0.52), 0.085, 0.06, "thigh")      # thigh: hip to knee
    ball((s * 0.10, 0, 0.52), 0.06, name="knee")                             # knee joint
    seg((s * 0.10, 0, 0.52), (s * 0.10, 0, 0.09), 0.06, 0.04, "shin")        # shin: knee to ankle
    ball((s * 0.10, -0.05, 0.05), 0.05, (0.9, 2.2, 0.8), "foot")             # foot: long, pointing forward (-Y)


# ---------------------------------------------------------------------
# STEP 4 - Join all parts into ONE mesh and make it smooth
# ---------------------------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')            # clear the selection
for p in parts:                                         # go through every part we made...
    p.select_set(True)                                  # ...and select it
bpy.context.view_layer.objects.active = parts[0]        # make the pelvis the "active" object (joins go into it)
bpy.ops.object.transform_apply(location=False,          # bake rotation and scale into the mesh
                               rotation=True,           # (Ctrl+A > Rotation & Scale) so modifiers
                               scale=True)              # and rigging behave correctly
bpy.ops.object.join()                                   # join everything into one object (Ctrl+J)
body = bpy.context.object                               # that joined object is our body
body.name = "Body"                                      # rename it
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')         # put its origin at the 3D cursor (world center, floor)

rm = body.modifiers.new("Remesh", 'REMESH')             # add a Remesh modifier
rm.mode = 'VOXEL'                                       # Voxel mode rebuilds the surface as one solid skin
rm.voxel_size = 0.012                                   # 1.2 cm voxels: smaller = more detail (and heavier)
bpy.ops.object.modifier_apply(modifier=rm.name)         # apply it: overlapping parts are now fused together

sm = body.modifiers.new("Smooth", 'SMOOTH')             # add a Smooth modifier
sm.iterations = 8                                       # how many times to smooth (Repeat)
sm.factor = 0.6                                         # how strong each smoothing pass is
bpy.ops.object.modifier_apply(modifier=sm.name)         # apply it: joints blend softly
bpy.ops.object.shade_smooth()                           # smooth shading so faces don't look faceted


# ---------------------------------------------------------------------
# STEP 5 - Skin-colored material
# ---------------------------------------------------------------------
skin = (0.85, 0.62, 0.5, 1)                               # RGBA color: light brown skin tone, fully opaque
mat = bpy.data.materials.new("Skin")                      # create a new material called "Skin"
mat.diffuse_color = skin                                  # color shown in Solid viewport mode
if mat.node_tree:                                         # if the material uses shader nodes (default in 5.x)...
    bsdf = mat.node_tree.nodes.get("Principled BSDF")     # ...find the main shader node
    if bsdf:                                              # if it exists...
        bsdf.inputs["Base Color"].default_value = skin    # ...set its Base Color (used in renders)
body.data.materials.append(mat)                           # give the material to the body mesh


# ---------------------------------------------------------------------
# STEP 6 - Create the armature (skeleton)
# ---------------------------------------------------------------------
bpy.ops.object.armature_add(enter_editmode=True,          # add an armature and go straight into Edit mode
                            location=(0, 0, 0))           # at the world center
arm = bpy.context.object                                  # the new armature object
arm.name = "Armature"                                     # name it
eb = arm.data.edit_bones                                  # list of bones we can edit (only works in Edit mode)
eb.remove(eb[0])                                          # delete the default bone; we make our own


def bone(name, head, tail, parent=None, connect=False):
    """Create one bone from head (start) to tail (end), optionally linked to a parent bone."""
    b = eb.new(name)              # make a new bone with this name
    b.head = head                 # start point (the thick end of the bone)
    b.tail = tail                 # end point (the thin tip)
    if parent:                    # if a parent bone was given...
        b.parent = eb[parent]     # ...this bone follows the parent when the parent moves
        b.use_connect = connect   # connect=True glues this bone's head to the parent's tail
    return b                      # return the bone (not used here, but handy)


# ---- Spine chain: each bone starts where the previous one ends ----
bone("hips",  (0, 0, 0.95), (0, 0, 1.10))                   # root bone: moving it moves the whole body
bone("spine", (0, 0, 1.10), (0, 0, 1.30), "hips", True)     # lower back
bone("chest", (0, 0, 1.30), (0, 0, 1.45), "spine", True)    # upper back / ribcage
bone("neck",  (0, 0, 1.45), (0, 0, 1.58), "chest", True)    # neck
bone("head",  (0, 0, 1.58), (0, 0, 1.82), "neck", True)     # head

for s, side in ((1, "L"), (-1, "R")):     # left side (+X, ".L") then right side (-X, ".R")
    # The ".L"/".R" endings let Blender mirror poses and weights automatically.
    bone(f"shoulder.{side}",  (s * 0.04, 0, 1.43), (s * 0.20, 0, 1.43), "chest")                     # collarbone
    bone(f"upper_arm.{side}", (s * 0.20, 0, 1.43), (s * 0.48, 0, 1.43), f"shoulder.{side}", True)    # upper arm
    bone(f"forearm.{side}",   (s * 0.48, 0, 1.43), (s * 0.74, 0, 1.43), f"upper_arm.{side}", True)   # forearm
    bone(f"hand.{side}",      (s * 0.74, 0, 1.43), (s * 0.86, 0, 1.43), f"forearm.{side}", True)     # hand
    bone(f"thigh.{side}",     (s * 0.09, 0, 0.95), (s * 0.10, 0, 0.52), "hips")                      # thigh (not connected: starts beside the hips)
    bone(f"shin.{side}",      (s * 0.10, 0, 0.52), (s * 0.10, 0, 0.09), f"thigh.{side}", True)       # shin
    bone(f"foot.{side}",      (s * 0.10, 0, 0.09), (s * 0.10, -0.15, 0.03), f"shin.{side}", True)    # foot (points forward)

bpy.ops.object.mode_set(mode='OBJECT')    # leave Edit mode (bones are saved)
arm.show_in_front = True                  # draw the bones on top of the body so you can see/click them


# ---------------------------------------------------------------------
# STEP 7 - Attach the body to the skeleton (skinning)
# ---------------------------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')           # clear selection
body.select_set(True)                                  # select the body first...
arm.select_set(True)                                   # ...then the armature
bpy.context.view_layer.objects.active = arm            # the armature must be ACTIVE (selected last)
bpy.ops.object.parent_set(type='ARMATURE_AUTO')        # Ctrl+P > With Automatic Weights:
                                                       # Blender decides which bone moves which part


# ---------------------------------------------------------------------
# STEP 8 - Add a light and a camera so you can render right away
# ---------------------------------------------------------------------
bpy.ops.object.light_add(type='SUN', location=(2, -3, 4))   # sun light above and in front
bpy.ops.object.camera_add(location=(0, -5, 1.1),            # camera 5 m in front, at chest height
                          rotation=(math.radians(90), 0, 0))  # tilt 90 degrees so it looks forward (+Y)
bpy.context.scene.camera = bpy.context.object               # make it the scene's active camera


# ---------------------------------------------------------------------
# STEP 9 - Save the file (only when a path was given on the command line)
# ---------------------------------------------------------------------
if "--" in sys.argv:                                 # command-line run: arguments after "--" are ours
    out = sys.argv[sys.argv.index("--") + 1]         # the first one is the output .blend path
    bpy.ops.wm.save_as_mainfile(filepath=out)        # save the .blend file there
    print("SAVED", out)                              # print a message so we know it worked
else:                                                # run inside Blender with Alt+P
    print("Done! Save with Ctrl+S.")                 # just tell the user to save it themselves
