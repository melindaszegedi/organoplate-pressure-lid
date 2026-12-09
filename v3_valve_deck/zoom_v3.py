"""Render a zoomed window of one sheet for checking: python zoom_v3.py dxf sheet x0 y0 x1 y1 out.png [dpi]"""
import sys
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
from ezdxf import bbox

dxf, sheet, x0, y0, x1, y1, out = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:7]), sys.argv[7]
dpi = int(sys.argv[8]) if len(sys.argv) > 8 else 200
ox = (sheet - 1) * 900
X0, Y0, X1, Y1 = ox + x0, y0, ox + x1, y1
doc = ezdxf.readfile(dxf)
msp = doc.modelspace()
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR, lineweight_scaling=0.5)


def inside(e):
    b = bbox.extents([e], fast=True)
    if not b.has_data:
        return True
    return not (b.extmax.x < X0 or b.extmin.x > X1 or b.extmax.y < Y0 or b.extmin.y > Y1)


w, h = (X1 - X0) / 25.4, (Y1 - Y0) / 25.4
fig = plt.figure(figsize=(w, h))
ax = fig.add_axes([0, 0, 1, 1])
Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(msp, finalize=True, filter_func=inside)
ax.set_xlim(X0, X1)
ax.set_ylim(Y0, Y1)
ax.set_aspect("equal")
ax.axis("off")
fig.savefig(out, dpi=dpi)
print("saved", out)
