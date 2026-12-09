"""Render sheet frames of the DXF to PNG/PDF for checking (ezdxf drawing add-on)."""
import sys
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy

SHEETS = [(i * 900, 0) for i in range(5)]


def render(dxf_path, out_prefix, sheets=None, dpi=110, pdf=None, zoom=None):
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                        lineweight_scaling=0.6)
    pages = PdfPages(pdf) if pdf else None
    for i, (ox, oy) in enumerate(SHEETS):
        if sheets and (i + 1) not in sheets:
            continue
        fig = plt.figure(figsize=(841 / 25.4, 594 / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ctx = RenderContext(doc)
        out = MatplotlibBackend(ax)
        # draw only entities inside the sheet window
        x0, y0, x1, y1 = ox - 1, oy - 1, ox + 842, oy + 595
        if zoom:
            x0, y0, x1, y1 = ox + zoom[0], oy + zoom[1], ox + zoom[2], oy + zoom[3]

        def inside(e):
            try:
                from ezdxf import bbox
                b = bbox.extents([e], fast=True)
                if not b.has_data:
                    return True
                return not (b.extmax.x < x0 or b.extmin.x > x1 or b.extmax.y < y0 or b.extmin.y > y1)
            except Exception:
                return True
        Frontend(ctx, out, config=cfg).draw_layout(msp, finalize=True, filter_func=inside)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.set_size_inches(841 / 25.4, 594 / 25.4)
        ax.set_position([0, 0, 1, 1])
        if pages:
            pages.savefig(fig)
        else:
            fig.savefig(f"{out_prefix}_sheet{i + 1}.png", dpi=dpi)
        plt.close(fig)
    if pages:
        pages.close()


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], sheets=[int(s) for s in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
