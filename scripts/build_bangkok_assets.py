"""
Bangkok Life - Low-Poly Hero Assets Generator for Blender 5.3
Generates 4 mobile-friendly GLB + BLEND assets in D:\Project\Roblox\BangkokLife\assets\
"""
import os
import math
import bpy
import bmesh

OUT_DIR = r"D:\Project\Roblox\BangkokLife\assets"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, radius, depth, loc, mat, rot=(0, 0, 0), verts=14):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_wheel(name, radius, width, loc, tire_mat, rim_mat):
    rot = (0.0, math.pi / 2.0, 0.0)
    tire = add_cyl(name + "_Tire", radius, width, loc, tire_mat, rot=rot, verts=14)
    rim = add_cyl(name + "_Rim", radius * 0.56, width + 0.02, loc, rim_mat, rot=rot, verts=10)
    return [tire, rim]


def scene_tri_count():
    total = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            total += len(bm.faces)
            bm.free()
    return total


def export_asset(stem):
    glb_path = os.path.join(OUT_DIR, f"{stem}.glb")
    blend_path = os.path.join(OUT_DIR, f"{stem}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_lights=False,
        export_cameras=False,
    )
    tris = scene_tri_count()
    print(f"[EXPORTED] {stem}: {tris} tris -> {glb_path}")


# ---------------------------------------------------------
# 1. BANGKOK TUK-TUK (Classic Blue/Yellow/Red)
# ---------------------------------------------------------
def build_tuktuk():
    clear_scene()
    m_blue = make_mat("TukTuk_Blue", (0.04, 0.18, 0.65), roughness=0.28, metallic=0.35)
    m_yellow = make_mat("TukTuk_Yellow", (0.95, 0.78, 0.08), roughness=0.35, metallic=0.1)
    m_red = make_mat("TukTuk_Red", (0.82, 0.08, 0.10), roughness=0.35)
    m_chrome = make_mat("Chrome", (0.85, 0.88, 0.90), roughness=0.15, metallic=0.9)
    m_canopy = make_mat("Canopy_Navy", (0.06, 0.10, 0.28), roughness=0.75)
    m_seat = make_mat("Seat_Crimson", (0.55, 0.07, 0.08), roughness=0.65)
    m_tire = make_mat("Tire_Rubber", (0.06, 0.06, 0.07), roughness=0.85)
    m_light = make_mat("Headlight", (1.0, 0.96, 0.8), roughness=0.1, emission=(1.0, 0.95, 0.75), emission_strength=3.0)
    m_tail = make_mat("Taillight", (1.0, 0.1, 0.1), roughness=0.2, emission=(1.0, 0.1, 0.1), emission_strength=2.5)
    m_glass = make_mat("Windshield", (0.55, 0.78, 0.90), roughness=0.1, metallic=0.1)

    # Chassis & Floor (length along Y: front is -Y, rear is +Y)
    add_box("Chassis", (1.35, 2.55, 0.22), (0, 0.0, 0.42), m_blue, bevel=0.04)
    # Front fairing / nose
    add_box("FrontNose", (0.95, 0.75, 0.95), (0, -1.05, 0.88), m_blue, rot=(math.radians(10), 0, 0), bevel=0.08)
    add_box("FrontStripe", (0.98, 0.15, 0.22), (0, -1.40, 0.85), m_yellow, bevel=0.02)
    add_box("FrontBumper", (1.15, 0.12, 0.12), (0, -1.48, 0.48), m_chrome, bevel=0.02)
    # Windshield
    add_box("WindshieldFrame", (1.02, 0.08, 0.62), (0, -0.92, 1.56), m_chrome, rot=(math.radians(-12), 0, 0))
    add_box("WindshieldGlass", (0.90, 0.04, 0.50), (0, -0.92, 1.56), m_glass, rot=(math.radians(-12), 0, 0))
    # Big round headlight
    add_cyl("HeadlightHousing", 0.16, 0.18, (0, -1.45, 1.02), m_chrome, rot=(math.pi / 2, 0, 0), verts=12)
    add_cyl("HeadlightLens", 0.13, 0.05, (0, -1.53, 1.02), m_light, rot=(math.pi / 2, 0, 0), verts=12)
    # Handlebars
    add_cyl("Handlebar", 0.03, 0.75, (0, -0.68, 1.18), m_chrome, rot=(0, math.pi / 2, 0), verts=8)
    # Rear body panels
    add_box("RearWall", (1.36, 0.18, 0.72), (0, 1.22, 0.86), m_blue, bevel=0.04)
    add_box("RearStripeY", (1.38, 0.20, 0.16), (0, 1.22, 0.72), m_yellow)
    add_box("RearStripeR", (1.38, 0.20, 0.12), (0, 1.22, 0.56), m_red)
    for sx in (-0.64, 0.64):
        add_box(f"SidePanel_{sx:+.1f}", (0.10, 1.15, 0.52), (sx, 0.68, 0.74), m_blue, bevel=0.02)
        add_box(f"RearLight_{sx:+.1f}", (0.18, 0.08, 0.12), (sx * 0.78, 1.33, 0.78), m_tail)
    # Driver & Passenger seats
    add_box("DriverSeat", (0.48, 0.45, 0.16), (0, -0.35, 0.74), m_seat, bevel=0.03)
    add_box("PassSeat", (1.18, 0.55, 0.20), (0, 0.78, 0.78), m_seat, bevel=0.04)
    add_box("PassBack", (1.18, 0.16, 0.55), (0, 1.06, 1.12), m_seat, bevel=0.04)
    # Chrome canopy posts & curved roof
    for px, py in [(-0.56, -0.78), (0.56, -0.78), (-0.62, 1.15), (0.62, 1.15)]:
        add_cyl(f"Post_{px}_{py}", 0.028, 1.12, (px, py, 1.48), m_chrome, verts=8)
    add_box("CanopyMain", (1.42, 2.15, 0.12), (0, 0.18, 2.04), m_canopy, bevel=0.05)
    add_box("CanopyTop", (1.20, 1.95, 0.10), (0, 0.18, 2.12), m_canopy, bevel=0.04)
    # 3 Wheels (1 front, 2 rear)
    add_wheel("Wheel_Front", 0.28, 0.16, (0, -1.18, 0.28), m_tire, m_chrome)
    add_wheel("Wheel_RearL", 0.30, 0.18, (-0.70, 0.85, 0.30), m_tire, m_chrome)
    add_wheel("Wheel_RearR", 0.30, 0.18, (0.70, 0.85, 0.30), m_tire, m_chrome)

    export_asset("bangkok_tuktuk")


# ---------------------------------------------------------
# 2. WIN MOTORBIKE TAXI (Orange/Black Commuter Scooter)
# ---------------------------------------------------------
def build_win_motorbike():
    clear_scene()
    m_orange = make_mat("Win_Orange", (0.98, 0.36, 0.04), roughness=0.3, metallic=0.15)
    m_black = make_mat("Moto_Black", (0.08, 0.08, 0.09), roughness=0.55)
    m_chrome = make_mat("Chrome", (0.85, 0.88, 0.90), roughness=0.15, metallic=0.9)
    m_tire = make_mat("Tire", (0.05, 0.05, 0.06), roughness=0.85)
    m_light = make_mat("Headlight", (1.0, 0.96, 0.8), roughness=0.1, emission=(1.0, 0.95, 0.75), emission_strength=3.0)
    m_tail = make_mat("Taillight", (1.0, 0.1, 0.1), roughness=0.2, emission=(1.0, 0.1, 0.1), emission_strength=2.5)

    # Frame & step-through body
    add_box("LowerFrame", (0.34, 1.25, 0.24), (0, 0.05, 0.44), m_black, bevel=0.03)
    add_box("RearBody", (0.44, 0.95, 0.36), (0, 0.35, 0.68), m_orange, bevel=0.05)
    add_box("FrontShield", (0.46, 0.26, 0.68), (0, -0.58, 0.78), m_orange, rot=(math.radians(-18), 0, 0), bevel=0.05)
    add_box("FrontFender", (0.22, 0.42, 0.10), (0, -0.76, 0.56), m_orange, bevel=0.03)
    # Headlight cowl & handlebars
    add_box("HeadCowl", (0.36, 0.24, 0.22), (0, -0.62, 1.12), m_orange, bevel=0.04)
    add_box("Headlight", (0.24, 0.06, 0.14), (0, -0.75, 1.12), m_light)
    add_cyl("Handlebar", 0.025, 0.72, (0, -0.54, 1.14), m_black, rot=(0, math.pi / 2, 0), verts=8)
    for sx in (-0.34, 0.34):
        add_cyl(f"Fork_{sx:+.1f}", 0.028, 0.62, (sx * 0.35, -0.70, 0.62), m_chrome, rot=(math.radians(-20), 0, 0), verts=8)
        add_box(f"Mirror_{sx:+.1f}", (0.12, 0.05, 0.08), (sx * 0.95, -0.56, 1.28), m_black)
    # Seat & rear rack + taillight + exhaust
    add_box("Seat", (0.36, 0.82, 0.16), (0, 0.22, 0.88), m_black, bevel=0.04)
    add_box("RearRack", (0.34, 0.28, 0.05), (0, 0.78, 0.88), m_chrome)
    add_box("Taillight", (0.22, 0.06, 0.10), (0, 0.84, 0.74), m_tail)
    add_cyl("Exhaust", 0.055, 0.72, (0.25, 0.42, 0.38), m_chrome, rot=(math.radians(82), 0, 0), verts=10)
    # 2 Wheels
    add_wheel("Wheel_F", 0.32, 0.11, (0, -0.78, 0.32), m_tire, m_chrome)
    add_wheel("Wheel_R", 0.32, 0.13, (0, 0.68, 0.32), m_tire, m_chrome)

    export_asset("win_motorbike")


# ---------------------------------------------------------
# 3. BANGKOK CREAM-RED BUS ("รถเมล์ร้อน" BMTA Classic)
# ---------------------------------------------------------
def build_bangkok_bus():
    clear_scene()
    m_cream = make_mat("Bus_Cream", (0.94, 0.89, 0.74), roughness=0.38)
    m_red = make_mat("Bus_Red", (0.76, 0.10, 0.12), roughness=0.35)
    m_glass = make_mat("Bus_Glass", (0.16, 0.24, 0.32), roughness=0.12, metallic=0.2)
    m_dark = make_mat("Bus_Dark", (0.12, 0.12, 0.14), roughness=0.7)
    m_chrome = make_mat("Chrome", (0.8, 0.82, 0.85), roughness=0.2, metallic=0.85)
    m_tire = make_mat("Tire", (0.06, 0.06, 0.07), roughness=0.85)
    m_light = make_mat("Headlight", (1.0, 0.95, 0.8), roughness=0.1, emission=(1.0, 0.95, 0.8), emission_strength=2.5)
    m_tail = make_mat("Taillight", (1.0, 0.12, 0.12), roughness=0.2, emission=(1.0, 0.12, 0.12), emission_strength=2.5)
    m_board = make_mat("RouteBoard", (0.95, 0.82, 0.18), roughness=0.3, emission=(0.95, 0.82, 0.18), emission_strength=1.2)

    # Main body (2.5m wide, 9.6m long, 3.1m tall)
    add_box("LowerRedBody", (2.48, 9.4, 1.05), (0, 0, 1.05), m_red, bevel=0.06)
    add_box("UpperCreamBody", (2.44, 9.3, 1.45), (0, 0, 2.28), m_cream, bevel=0.08)
    add_box("RoofCap", (2.26, 8.9, 0.18), (0, 0, 3.06), m_cream, bevel=0.05)
    # Roof vents
    for y in (-2.6, 0.0, 2.6):
        add_box(f"RoofVent_{y}", (0.9, 0.75, 0.14), (0, y, 3.18), m_dark, bevel=0.02)
    # Side window bands
    for sx in (-1.23, 1.23):
        add_box(f"SideWin_{sx:+.1f}", (0.06, 8.2, 0.88), (sx, 0.1, 2.26), m_glass)
    # Front windshield & route sign board
    add_box("FrontWindshield", (2.18, 0.08, 1.02), (0, -4.66, 2.22), m_glass)
    add_box("RouteSign", (1.40, 0.08, 0.28), (0, -4.66, 2.84), m_board)
    add_box("FrontGrille", (1.50, 0.08, 0.42), (0, -4.71, 1.02), m_dark)
    add_box("FrontBumper", (2.52, 0.22, 0.24), (0, -4.75, 0.62), m_chrome, bevel=0.03)
    add_box("RearBumper", (2.52, 0.22, 0.24), (0, 4.75, 0.62), m_dark, bevel=0.03)
    add_box("RearWindow", (1.95, 0.08, 0.85), (0, 4.66, 2.24), m_glass)
    for sx in (-0.92, 0.92):
        add_box(f"Headlight_{sx:+.1f}", (0.34, 0.08, 0.20), (sx, -4.72, 1.00), m_light)
        add_box(f"Taillight_{sx:+.1f}", (0.34, 0.08, 0.20), (sx, 4.72, 1.00), m_tail)
    # 4 Wheels
    for sx in (-1.18, 1.18):
        add_wheel(f"Wheel_F_{sx:+.1f}", 0.50, 0.28, (sx, -2.95, 0.50), m_tire, m_chrome)
        add_wheel(f"Wheel_R_{sx:+.1f}", 0.50, 0.34, (sx, 2.75, 0.50), m_tire, m_chrome)

    export_asset("bangkok_bus")


# ---------------------------------------------------------
# 4. MODERN BANGKOK BTS SKYTRAIN CAR (Sleek Aerodynamic)
# ---------------------------------------------------------
def build_bts_car():
    clear_scene()
    m_silver = make_mat("BTS_Silver", (0.82, 0.85, 0.88), roughness=0.25, metallic=0.55)
    m_green = make_mat("BTS_Green", (0.02, 0.55, 0.28), roughness=0.3, metallic=0.15)
    m_gold = make_mat("BTS_Gold", (0.94, 0.74, 0.14), roughness=0.3, metallic=0.3)
    m_glass = make_mat("BTS_Glass", (0.10, 0.18, 0.26), roughness=0.08, metallic=0.3)
    m_dark = make_mat("BTS_Dark", (0.15, 0.16, 0.18), roughness=0.7)
    m_light = make_mat("BTS_Headlight", (1.0, 0.98, 0.90), roughness=0.1, emission=(1.0, 0.98, 0.9), emission_strength=3.0)
    m_led = make_mat("BTS_DestLED", (1.0, 0.55, 0.1), roughness=0.2, emission=(1.0, 0.55, 0.1), emission_strength=2.2)

    # Single aerodynamic BTS carriage (12m long along X so it aligns with track X-axis!)
    add_box("BodyShell", (11.6, 2.95, 2.65), (0, 0, 1.75), m_silver, bevel=0.14)
    add_box("Undercarriage", (11.0, 2.40, 0.45), (0, 0, 0.38), m_dark)
    # Green & Gold signature livery stripes along both sides
    for sy in (-1.49, 1.49):
        add_box(f"GreenStripe_{sy:+.1f}", (11.4, 0.05, 0.34), (0, sy, 1.15), m_green)
        add_box(f"GoldStripe_{sy:+.1f}", (11.4, 0.05, 0.14), (0, sy, 0.88), m_gold)
        # Window band + 3 door frames per side
        add_box(f"WinBand_{sy:+.1f}", (10.4, 0.06, 0.92), (0, sy, 2.10), m_glass)
        for dx in (-3.2, 0.0, 3.2):
            add_box(f"Door_{sy:+.1f}_{dx}", (1.35, 0.08, 1.92), (dx, sy, 1.56), m_silver, bevel=0.02)
            add_box(f"DoorGlass_{sy:+.1f}_{dx}", (1.05, 0.10, 0.92), (dx, sy, 2.02), m_glass)
    # Front/Rear cab windshields + destination LED + headlights
    for ex in (-5.82, 5.82):
        add_box(f"CabGlass_{ex:+.1f}", (0.12, 2.35, 1.15), (ex, 0, 2.18), m_glass)
        add_box(f"DestLED_{ex:+.1f}", (0.14, 1.45, 0.24), (ex, 0, 2.86), m_led)
        for sy in (-0.95, 0.95):
            add_box(f"Headlight_{ex:+.1f}_{sy:+.1f}", (0.14, 0.42, 0.22), (ex, sy, 1.02), m_light)
    # Roof HVAC pods
    for rx in (-3.0, 3.0):
        add_box(f"HVAC_{rx:+.1f}", (2.6, 1.85, 0.32), (rx, 0, 3.22), m_silver, bevel=0.06)
    # Bogies (wheel trucks)
    for bx in (-3.6, 3.6):
        add_box(f"Bogie_{bx:+.1f}", (2.1, 2.25, 0.40), (bx, 0, 0.32), m_dark)

    export_asset("bts_train_car")


if __name__ == "__main__":
    build_tuktuk()
    build_win_motorbike()
    build_bangkok_bus()
    build_bts_car()
    print("ALL 4 BANGKOK HERO ASSETS EXPORTED!")
