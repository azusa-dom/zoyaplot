"""Run python -m examples.gallery from the checkout to rebuild the simulated studies."""

import argparse
from pathlib import Path
import shutil
import subprocess

import matplotlib as mpl

from . import spatial, agreement, temporal, wave
from .common import HERE

STUDIES = (spatial, agreement, temporal, wave)


def standalone_tables(out):
    """Make the editable public download independent of the source tree."""
    template = (out / "tables.tex").read_text(encoding="utf8")
    macros = (out / "compact-tables.tex").read_text(encoding="utf8")
    template = template.replace(r"\input{compact-tables.tex}", macros)
    template = template.replace(r"\input{#1.tex}", "#1")
    for study in STUDIES:
        name = Path(study.__file__).stem
        body = (out / (name + ".tex")).read_text(encoding="utf8")
        rows = (out / (name + "-rows.tex")).read_text(encoding="utf8")
        body = body.replace(r"\input{" + name + "-rows.tex}", rows)
        template = template.replace(r"\showtable{" + name + "}", "\\showtable{%\n" + body + "}")
    (out / "gallery-tables.tex").write_text(template, encoding="utf8")


def build(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(
        HERE.parents[1] / "skills/compact-paper/assets/compact-tables.tex",
        out / "compact-tables.tex",
    )
    for template in ("tables.tex", "plates.tex"):
        shutil.copyfile(HERE / template, out / template)
    with mpl.rc_context():
        for study in STUDIES:
            study.generate(out)
    standalone_tables(out)


def compile_tables(out):
    for source in ("gallery-tables.tex", "plates.tex"):
        subprocess.run(["tectonic", source], cwd=out, check=True)
    subprocess.run(
        ["pdftoppm", "-png", "-r", "285", "gallery-tables.pdf", "table"], cwd=out, check=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=HERE.parent / "out/gallery",
        help="New output directory, must not exist",
    )
    parser.add_argument(
        "--tables",
        action="store_true",
        help="Compile tables, paired pages and table previews with Tectonic and Poppler",
    )
    args = parser.parse_args()
    build(args.out)
    if args.tables:
        compile_tables(args.out)
    print(f"Gallery written to {args.out}")
