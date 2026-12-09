"""Offscreen renders of the V3 3D model (VTK + EGL): exploded stack, assembled lid, cut-away.

python render3d_v3.py outdir
"""
import os
import sys
import numpy as np
import vtk
from PIL import Image, ImageDraw, ImageFont
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import build_step_v3 as B
from v3geom import P3, CH3, z3

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "."
Z = z3()
FONT = None
for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
    if os.path.exists(f):
        FONT = f


def font(sz):
    return ImageFont.truetype(FONT, sz) if FONT else ImageFont.load_default()


def polydata(wp, tol=0.04, ang=0.35):
    pts_all, tris_all, off = [], [], 0
    for s in wp.vals():
        if not hasattr(s, "tessellate"):
            continue
        v, t = s.tessellate(tol, ang)
        if not v:
            continue
        pts_all.append(np.array([[p.x, p.y, p.z] for p in v]))
        tris_all.append(np.array(t) + off)
        off += len(v)
    if not pts_all:
        return None
    pts = np.vstack(pts_all)
    tris = np.vstack(tris_all)
    pd = vtk.vtkPolyData()
    vp = vtk.vtkPoints()
    vp.SetData(numpy_to_vtk(pts.astype(np.float64), deep=True))
    pd.SetPoints(vp)
    cells = np.hstack([np.full((len(tris), 1), 3), tris]).astype(np.int64).ravel()
    ca = vtk.vtkCellArray()
    ca.SetCells(len(tris), numpy_to_vtkIdTypeArray(cells, deep=True))
    pd.SetPolys(ca)
    nf = vtk.vtkPolyDataNormals()
    nf.SetInputData(pd)
    nf.SetFeatureAngle(35)
    nf.Update()
    return nf.GetOutput()


# explode offsets (mm, +z) per part
EXPLODE = {
    "V2_CB_carrier_base": -40, "V2_REF_OrganoPlate_3lane40_simplified": -25, "V2_STUD_M4": -40,
    "V2_SK_skirt_frame": 0, "V2_FG_face_gasket": -8, "V2_F0_sealing_plate": 0, "V2_F1_channel_plate": 0,
    "V2_F2_reservoir_block": 0, "V2_PIN_inlet_capillary_resistors": 0, "V2_PIN_outlet": 0, "V2_CV_umbrella_valves_ModeR": 0,
    "V2_CG_cover_gasket": 12, "V2_MEM_ptfe_membrane": 20,
    "V3_M1a_chamber_layer": 30, "V3_M1b_chamber_cap": 40, "V3_B1_buffer_block_3x4mm": 52, "V3_G1_pocket_gasket": 68,
    "V3_PCBS_sensor_board": 78, "V3_SENSOR_DPS368_x81": 78, "V3_G2_manifold_gasket": 88,
    "V3_M2_valve_manifold_6_layers": 100, "V3_FILL_restrictor_PEEK125um_x80": 100, "V3_BLEED_restrictor_PEEKsil25um_x80": 100,
    "V3_PURGE_capillaries_x6": 100, "V3_COUPLER_18G_x8": 100,
    "V3_VALVE_Lee_LHD_2port_x80_envelope": 118, "V3_PCBV_valve_board": 140,
    "V3_STUD_M3_x8": None, "V3_SPACER_17p8_x8": None,
}
LABELS = [  # part, label, anchor (x, y, z-offset from layer mid)
    ("V3_PCBV_valve_board", "PCB-V valve board"),
    ("V3_VALVE_Lee_LHD_2port_x80_envelope", "80 Lee 2-port valves"),
    ("V3_M2_valve_manifold_6_layers", "M2 valve manifold (6 layers)"),
    ("V3_G2_manifold_gasket", "G2 gasket"),
    ("V3_PCBS_sensor_board", "PCB-S + 80 sensors"),
    ("V3_G1_pocket_gasket", "G1 gasket"),
    ("V3_B1_buffer_block_3x4mm", "B1 buffer block (80 pockets)"),
    ("V3_M1b_chamber_cap", "M1b chamber cap"),
    ("V3_M1a_chamber_layer", "M1a outlet chambers"),
    ("V2_MEM_ptfe_membrane", "V2 membrane"),
    ("V2_CG_cover_gasket", "V2 cover gasket"),
    ("V2_F2_reservoir_block", "V2 reservoir lid (F0-F2, pins)"),
    ("V2_REF_OrganoPlate_3lane40_simplified", "OrganoPlate 3-lane 40"),
    ("V2_CB_carrier_base", "V2 carrier"),
]


def make_renderer(size):
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.SetSize(*size)
    rw.SetMultiSamples(8)
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.SetBackground2(0.90, 0.92, 0.95)
    ren.GradientBackgroundOn()
    rw.AddRenderer(ren)
    return rw, ren


def add_actor(ren, pd, col, dz=0.0, clip=None):
    m = vtk.vtkPolyDataMapper()
    m.SetInputData(pd)
    if clip is not None:
        m.AddClippingPlane(clip)
    a = vtk.vtkActor()
    a.SetMapper(m)
    r, g, b, alpha = col
    a.GetProperty().SetColor(r, g, b)
    a.GetProperty().SetOpacity(min(1.0, alpha + 0.25) if alpha < 1 else 1.0)
    a.GetProperty().SetSpecular(0.25)
    a.GetProperty().SetSpecularPower(25)
    a.SetPosition(0, 0, dz)
    ren.AddActor(a)
    return a


def pan(cam, frac_x, frac_y=0.0):
    """Move the camera sideways (fractions of the view width / height) so the model sits off-centre."""
    import math
    fp = np.array(cam.GetFocalPoint())
    pos = np.array(cam.GetPosition())
    up = np.array(cam.GetViewUp())
    vd = fp - pos
    dist = np.linalg.norm(vd)
    vd /= dist
    right = np.cross(vd, up)
    right /= np.linalg.norm(right)
    up2 = np.cross(right, vd)
    h = 2 * dist * math.tan(math.radians(cam.GetViewAngle() / 2))
    w = h * 1.0
    shift = right * frac_x * w + up2 * frac_y * h
    cam.SetFocalPoint(*(fp + shift))
    cam.SetPosition(*(pos + shift))


def spread(ys, gap, lo, hi):
    """Push label y positions apart (sorted order kept), within [lo, hi]."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    prev = lo - gap
    for i in order:
        out[i] = max(out[i], prev + gap)
        prev = out[i]
    nxt = hi + gap
    for i in reversed(order):
        out[i] = min(out[i], nxt - gap)
        nxt = out[i]
    return out


def to_display(ren, rw, p):
    c = vtk.vtkCoordinate()
    c.SetCoordinateSystemToWorld()
    c.SetValue(*p)
    x, y = c.GetComputedDoubleDisplayValue(ren)
    return x, rw.GetSize()[1] - y


def snapshot(rw, path):
    rw.Render()
    w = vtk.vtkWindowToImageFilter()
    w.SetInput(rw)
    w.SetScale(1)
    w.ReadFrontBufferOff()
    w.Update()
    p = vtk.vtkPNGWriter()
    p.SetFileName(path)
    p.SetInputConnection(w.GetOutputPort())
    p.Write()


def main():
    parts = B.build_parts()
    pds = {}
    for name, (wp, col) in parts.items():
        pd = polydata(wp)
        if pd is not None:
            pds[name] = (pd, col.toTuple())
    size = (2200, 1750)
    # ---------------- exploded
    rw, ren = make_renderer(size)
    for name, (pd, col) in pds.items():
        dz = EXPLODE.get(name, 0)
        if dz is None:
            continue
        add_actor(ren, pd, col, dz)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(0, 0, 70)
    cam.SetPosition(260, -330, 300)
    cam.SetViewUp(0, 0, 1)
    ren.ResetCamera()
    cam.Zoom(1.0)
    pan(cam, 0.16, 0.03)
    rw.Render()
    path = os.path.join(OUTDIR, "V3_exploded.png")
    snapshot(rw, path)
    img = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(img)
    f = font(30)
    ft = font(44)
    zmid = {"V3_PCBV_valve_board": Z["pcbv"], "V3_VALVE_Lee_LHD_2port_x80_envelope": Z["m2_top"] + 9,
            "V3_M2_valve_manifold_6_layers": Z["m2"] + 6, "V3_G2_manifold_gasket": Z["g2"],
            "V3_PCBS_sensor_board": Z["pcbs"], "V3_G1_pocket_gasket": Z["g1"], "V3_B1_buffer_block_3x4mm": Z["b1"] + 6,
            "V3_M1b_chamber_cap": Z["m1b"] + 1.5, "V3_M1a_chamber_layer": Z["m1a"] + 1, "V2_MEM_ptfe_membrane": Z["mem"],
            "V2_CG_cover_gasket": Z["cg"], "V2_F2_reservoir_block": Z["f2"] + 4, "V2_REF_OrganoPlate_3lane40_simplified": -7,
            "V2_CB_carrier_base": Z["cb_bot"] + 4}
    xs = 1600
    anchors = []
    for name, lab in LABELS:
        dz = EXPLODE[name]
        corner = {"V2_F2_reservoir_block": (80, -55), "V2_CB_carrier_base": (80, -55), "V2_CG_cover_gasket": (60, -35.75),
                  "V2_MEM_ptfe_membrane": (60, -35.75), "V2_REF_OrganoPlate_3lane40_simplified": (63.9, -42.7),
                  "V3_VALVE_Lee_LHD_2port_x80_envelope": (54.2, -28.1)}.get(name, (68, -48))
        anchors.append(to_display(ren, rw, (corner[0], corner[1], zmid[name] + dz)))
    ty = spread([a[1] for a in anchors], 46, 150, size[1] - 40)
    for (name, lab), (px, py), y in zip(LABELS, anchors, ty):
        d.line([(px, py), (xs - 60, y), (xs - 10, y)], fill=(90, 90, 90), width=2)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(90, 90, 90))
        col = (20, 60, 160) if name.startswith("V3") else (90, 90, 90)
        d.text((xs, y - 17), lab, font=f, fill=col)
    d.rectangle([28, 22, 1420, 128], fill=(255, 255, 255))
    d.text((40, 30), "Pressure lid V3 - valve deck (exploded)", font=ft, fill=(20, 20, 20))
    d.text((40, 84), "blue labels = new parts above the V2 membrane; grey = V2 parts reused unchanged", font=f, fill=(90, 90, 90))
    img.save(path)
    print("saved", path)
    # ---------------- assembled + cut-away through chip row A (TI row)
    for tag, clip in (("assembled", None), ("cutaway", True)):
        rw, ren = make_renderer(size)
        plane = None
        if clip:
            plane = vtk.vtkPlane()
            y0 = CH3[0]["cy"] + 3.375
            plane.SetOrigin(0, y0, 0)
            plane.SetNormal(0, 1, 0)
        for name, (pd, col) in pds.items():
            if name == "V2_CB_carrier_base" and clip:
                pass
            add_actor(ren, pd, col, 0.0, plane)
        cam = ren.GetActiveCamera()
        if clip:
            cam.SetFocalPoint(-25, CH3[0]["cy"], 40)
            cam.SetPosition(-25 + 90, CH3[0]["cy"] - 260, 140)
        else:
            cam.SetFocalPoint(0, 0, 30)
            cam.SetPosition(230, -280, 260)
        cam.SetViewUp(0, 0, 1)
        ren.ResetCamera()
        cam.Zoom(1.05 if not clip else 1.7)
        pan(cam, 0.0, 0.04 if not clip else 0.0)
        path = os.path.join(OUTDIR, f"V3_{tag}.png")
        snapshot(rw, path)
        img = Image.open(path).convert("RGB")
        d = ImageDraw.Draw(img)
        title = ("Pressure lid V3 on the plate: 8 tube ports + 1 cable instead of 160 tubes" if not clip else
                 "Cut-away through the TI row of chip row A: supply gallery, valve bosses, buffer pockets, chambers")
        tw = d.textlength(title, font=font(40))
        d.rectangle([28, 22, 52 + tw, 82], fill=(255, 255, 255))
        d.text((40, 30), title, font=font(40), fill=(20, 20, 20))
        img.save(path)
        print("saved", path)


if __name__ == "__main__":
    main()
