"""bpy helpers for drawn-anime-shot (Blender 5.x, Grease Pencil v3).

    from gp_ink import ink_lineart, set_boil
    gp = ink_lineart(camera, color=(0.07, 0.05, 0.09), radius=0.006)
    set_boil(gp, seed=1007, amount=0.012)    # call once per DRAWING before rendering it
"""
import bpy


def ink_material(name="ink", color=(0.07, 0.05, 0.09)):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = (*color, 1.0)
    # create_gpencil_data() leaves stroke display OFF in Blender 5.3: lines exist but render
    # invisible. show_stroke is deprecated (removal planned for 6.0) but still decides it.
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        m.grease_pencil.show_stroke = True
        m.grease_pencil.show_fill = False
    return m


def ink_lineart(camera, color=(0.07, 0.05, 0.09), radius=0.006, crease=True, intersections=True, name="ink"):
    """A Grease Pencil object whose Line Art modifier traces the whole scene from `camera`,
    plus Thickness (pressure taper) and Noise (boil) modifiers."""
    data = bpy.data.grease_pencils.new(name)
    layer = data.layers.new("lines")
    layer.frames.new(bpy.context.scene.frame_current)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    mat = ink_material(name + "_mat", color)
    data.materials.append(mat)
    la = obj.modifiers.new("lineart", "LINEART")
    la.source_type = "SCENE"
    la.use_custom_camera = True
    la.source_camera = camera
    la.target_layer = "lines"
    la.target_material = mat
    la.radius = radius
    la.use_contour = True
    la.use_crease = crease
    la.use_intersection = intersections
    la.use_material = True
    la.crease_threshold = 2.27  # ~130°: only real folds, not mesh noise
    la.smooth_tolerance = 0.02
    th = obj.modifiers.new("taper", "GREASE_PENCIL_THICKNESS")
    th.thickness_factor = 1.0
    try:  # brush-like taper: thin at both ends, full in the middle (Blender 5.x CurveMapping)
        th.use_custom_curve = True
        cv = th.custom_curve.curves[0]
        cv.points[0].location = (0.0, 0.25)
        cv.points[-1].location = (1.0, 0.25)
        cv.points.new(0.5, 1.0)
        th.custom_curve.update()
    except Exception as e:  # keep going without taper rather than fail the shot
        print("taper curve not set:", e)
    nz = obj.modifiers.new("boil", "GREASE_PENCIL_NOISE")
    nz.factor = 0.012
    nz.factor_thickness = 0.45
    nz.factor_strength = 0.0
    nz.noise_scale = 0.35
    nz.use_random = True
    nz.step = 1
    return obj


def set_boil(obj, seed, amount=None):
    """Reseed the line wobble for a new drawing (boil changes per drawing, not per frame)."""
    nz = obj.modifiers["boil"]
    nz.seed = int(seed)
    if amount is not None:
        nz.factor = amount
