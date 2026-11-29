"""Copy the figures and the bibliography the draft uses into docs/paper/draft/, so that folder compiles on its own
(e.g. uploaded to Overleaf). Rerun after regenerating a figure or editing docs/paper/references.bib."""
import shutil
from pathlib import Path

DRAFT = Path("docs/paper/draft")
FIGS = ["pipeline.pdf", "comparison_UIEB.jpg", "where_it_differs.jpg", "sensitivity.png"]
(DRAFT / "figures").mkdir(exist_ok=True)
for f in FIGS:
    shutil.copy2(Path("figures") / f, DRAFT / "figures" / f)
shutil.copy2("docs/paper/references.bib", DRAFT / "references.bib")
print("copied", len(FIGS), "figures and references.bib")
