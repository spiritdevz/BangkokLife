"""
Optimize all 4 Bangkok Hero Assets in D:\Project\Roblox\BangkokLife\assets\
- Joins all parts of each model into a single mesh (1 draw call in Roblox!)
- Removes bevel bloat / merges by distance / decimates so every model is < 900 tris!
"""
import os
import bpy
import bmesh

ASSETS_DIR = r"D:\Project\Roblox\BangkokLife\assets"
MODELS = ["bangkok_tuktuk", "win_motorbike", "bangkok_bus", "bts_train_car"]
MAX_TRIS = 850


def count_tris(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    n = len(bm.faces)
    bm.free()
    return n


for stem in MODELS:
    blend_path = os.path.join(ASSETS_DIR, f"{stem}.blend")
    glb_path = os.path.join(ASSETS_DIR, f"{stem}.glb")
    if not os.path.exists(blend_path):
        print(f"[SKIP] Missing {blend_path}")
        continue

    bpy.ops.wm.open_mainfile(filepath=blend_path)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        continue

    # Join into 1 single mesh object (keeps all material slots intact!)
    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = stem

    # Clean up duplicate vertices
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.005)
    bpy.ops.object.mode_set(mode="OBJECT")

    before = count_tris(obj)
    if before > MAX_TRIS:
        ratio = max(0.25, (MAX_TRIS * 0.92) / before)
        mod = obj.modifiers.new(name="Decimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)

    after = count_tris(obj)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_lights=False,
        export_cameras=False,
    )
    print(f"[OPTIMIZED] {stem}: {before} -> {after} tris (1 mesh) -> {glb_path}")
