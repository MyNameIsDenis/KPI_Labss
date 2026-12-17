"""Рендер усіх моделей (*.mmd та *.puml) у SVG поруч із джерелом.

Використання:
    python "#TOOLS/render.py"                 # усі lab*/**/*.mmd та *.puml у корені репозиторію
    python "#TOOLS/render.py" <файл|папка>... # лише вказані

Потрібен Node.js (@mermaid-js/mermaid-cli) для .mmd і Java + #TOOLS/plantuml.jar для .puml.
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent
MMDC = ["npx", "-y", "@mermaid-js/mermaid-cli@11"]
CONFIG = TOOLS / "mermaid-config.json"
PLANTUML_JAR = TOOLS / "plantuml.jar"


def collect(args):
    if not args:
        return sorted(list(ROOT.glob("lab*/**/*.mmd")) + list(ROOT.glob("lab*/**/*.puml")))
    out = []
    for a in args:
        p = pathlib.Path(a).resolve()
        if p.is_dir():
            out += sorted(list(p.rglob("*.mmd")) + list(p.rglob("*.puml")))
        else:
            out.append(p)
    return out


def render_mmd(src: pathlib.Path):
    dst = src.with_suffix(".svg")
    cmd = MMDC + ["-i", str(src), "-o", str(dst), "-c", str(CONFIG), "-b", "white"]
    res = subprocess.run(cmd, capture_output=True, text=True, shell=(sys.platform == "win32"))
    if res.returncode != 0 or not dst.exists():
        sys.stderr.write(res.stdout + res.stderr)
        raise SystemExit(f"Помилка рендеру Mermaid: {src}")
    print(f"OK  {dst.relative_to(ROOT) if ROOT in dst.parents else dst}")


def render_puml(src: pathlib.Path):
    dst = src.with_suffix(".svg")
    cmd = ["java", "-jar", str(PLANTUML_JAR), "-tsvg", "-charset", "UTF-8", str(src)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not dst.exists():
        sys.stderr.write(res.stdout + res.stderr)
        raise SystemExit(f"Помилка рендеру PlantUML: {src}")
    print(f"OK  {dst.relative_to(ROOT) if ROOT in dst.parents else dst}")


if __name__ == "__main__":
    for f in collect(sys.argv[1:]):
        if f.suffix == ".puml":
            render_puml(f)
        else:
            render_mmd(f)
