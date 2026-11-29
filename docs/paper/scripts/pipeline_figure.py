"""Draft pipeline figure: CDEF's stages with the two extensions highlighted. Writes figures/pipeline.pdf and .png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, MUTED, EXT, EXT_FILL, BOX = "#1f2328", "#57606a", "#b35900", "#fff1e0", "#f6f8fa"
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.set_xlim(-1, 110); ax.set_ylim(0, 42); ax.axis("off")


def box(x, y, w, h, text, ext=False, fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.2",
                                fc=EXT_FILL if ext else BOX, ec=EXT if ext else MUTED, lw=1.6 if ext else 1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.25)
    return (x, y, w, h)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.0,
                                                                  shrinkA=0, shrinkB=0, mutation_scale=9))


box(0, 17, 8, 8, "Raw\nimage")
box(11, 17, 13, 8, "Tone\ndiscrimination\n(bluish / greenish)")
box(27, 17, 14, 8, "Luminance\ncompensation\nICSP illumination,\nbrightest channel", ext=True, fs=8)
box(44, 17, 11, 8, "Color\ncompensation")
for x0, x1 in ((8, 11), (24, 27), (41, 44)):
    arrow(x0, 21, x1, 21)
ax.text(34, 27.2, "replaces BIMEF (gap 1)", ha="center", fontsize=7.5, color=EXT, style="italic")

inputs = [(31, "F1  statistical\ntone map"), (24, "F2  gray-world\ntone map"), (11, "F3  CBM\n(contours)"), (4, "F4  IDE\n(dehazing)")]
for y, t in inputs:
    box(60, y, 15, 6, t, fs=8)
arrow(55, 21, 60, 34); arrow(55, 21, 60, 27)          # the tone maps come from the compensated image
ax.plot([58, 58], [27, 7], color=MUTED, lw=1.0, ls=(0, (3, 2)))  # CBM and IDE work on the base tone map
ax.plot([58, 60], [27, 27], color=MUTED, lw=1.0, ls=(0, (3, 2)))
arrow(58, 14, 60, 14); arrow(58, 7, 60, 7)
ax.text(67.5, 20.5, "F3, F4 use the base:\nF1 if greenish, else F2", ha="center", va="center", fontsize=7, color=MUTED)
box(79, 13, 12, 16, "Multiscale\nexposure fusion\n(YCbCr; contrast x\nsaturation x saliency\nx exposure weights)", fs=7.5)
for y, _ in inputs:
    arrow(75, y + 3, 79, 21)
box(94, 15, 13, 12, "MLLE locally\nadaptive contrast\non L* (Eqs. 10-14)", ext=True, fs=8)
arrow(91, 21, 94, 21)
ax.text(100.5, 28.6, "added (gap 2)", ha="center", fontsize=7.5, color=EXT, style="italic")
ax.text(100.5, 12.2, "output", ha="center", fontsize=8, color=INK)
ax.text(0, 1, "Gray: CDEF (Yuan et al., JOE 2025), unchanged.  Orange: this work.", fontsize=7.5, color=MUTED)
fig.tight_layout()
fig.savefig("figures/pipeline.pdf"); fig.savefig("figures/pipeline.png", dpi=200)
