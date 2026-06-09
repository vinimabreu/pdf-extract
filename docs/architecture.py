"""Render docs/architecture.png. Run: python docs/architecture.py"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

INK = "#312e81"      # indigo-900
ACCENT = "#4f46e5"   # indigo-600
SOFT = "#eef2ff"     # indigo-50
LINE = "#6366f1"     # indigo-500
GRAY = "#475569"

fig, ax = plt.subplots(figsize=(12, 5.2))
ax.set_xlim(0, 12)
ax.set_ylim(0, 5.2)
ax.axis("off")


def stage(x, title, options, w=2.45, y=2.7, h=1.5):
    box = mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
        linewidth=2, edgecolor=ACCENT, facecolor=SOFT,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center",
            fontsize=12.5, fontweight="bold", color=INK)
    for i, opt in enumerate(options):
        ax.text(x + w / 2, y + h - 0.72 - i * 0.32, opt, ha="center", va="center",
                fontsize=9.2, color=GRAY)
    return x + w


def arrow(x0, x1, y=3.45):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=LINE, lw=2.4))


# input
ax.text(0.55, 3.45, "PDF", ha="center", va="center", fontsize=13,
        fontweight="bold", color=INK)
ax.text(0.55, 3.05, "digital or\nscanned", ha="center", va="center",
        fontsize=8.5, color=GRAY)

arrow(1.15, 1.65)
end = stage(1.7, "OCR", ["local:", "text-layer + Tesseract", "AWS Textract"])
arrow(end + 0.05, end + 0.55)
end = stage(end + 0.6, "Extractor", ["rules (key-free)", "Anthropic", "AWS Bedrock"])
arrow(end + 0.05, end + 0.55)
end = stage(end + 0.6, "Validate", ["Pydantic schema", "errors reported"])
arrow(end + 0.05, end + 0.55)

ax.text(end + 1.15, 3.45, "JSON", ha="center", va="center", fontsize=13,
        fontweight="bold", color=INK)
ax.text(end + 1.15, 3.05, "validated\nrecord", ha="center", va="center",
        fontsize=8.5, color=GRAY)

ax.text(6, 1.55,
        "Default path runs with no cloud account: local OCR + rule-based extractor.\n"
        "Swap in AWS Textract or an LLM (Anthropic / Bedrock) per run with one flag.",
        ha="center", va="center", fontsize=10.3, color=GRAY)

ax.text(6, 4.85, "pdf-extract", ha="center", va="center",
        fontsize=15, fontweight="bold", color=ACCENT)

plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "architecture.png")
plt.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
print(f"wrote {out}")
