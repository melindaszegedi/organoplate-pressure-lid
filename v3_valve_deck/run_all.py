"""Rebuild every V3 output in one go.

    pip install ezdxf shapely matplotlib numpy cadquery vtk pillow
    python run_all.py            (add --no-3d to skip the STEP model and renders, which take a few minutes)

Outputs go to ./out_v3/. All dimensions live in v3geom.py (V3 parts) and v2geom.py (the V2 reservoir lid).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_v3")
os.makedirs(OUT, exist_ok=True)


def run(*args):
    print(">", " ".join(args))
    subprocess.run([sys.executable, *args], cwd=HERE, check=True)


run("verify_v3.py")
run("node_sim.py", os.path.join(OUT, "node_sim.json"))
run("build_dxf_v3.py", os.path.join(OUT, "OrganoPlate3L40_PressureLid_V3.dxf"), os.path.join(OUT, "node_sim.json"))
run("-c", "from render_v3 import render; render(r'%s', None, pdf=r'%s')" % (
    os.path.join(OUT, "OrganoPlate3L40_PressureLid_V3.dxf"), os.path.join(OUT, "OrganoPlate3L40_PressureLid_V3_sheets.pdf")))
run("export_csv_v3.py", os.path.join(OUT, "OrganoPlate3L40_PressureLid_V3_node_map.csv"))
run("fabpack_v3.py", os.path.join(OUT, "PressureLid_V3_fabrication_pack"))
if "--no-3d" not in sys.argv:
    run("build_step_v3.py", os.path.join(OUT, "OrganoPlate3L40_PressureLid_V3_3D.step"))
    run("render3d_v3.py", OUT)
print("done ->", OUT)
