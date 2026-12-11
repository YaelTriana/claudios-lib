#!/usr/bin/env python3
"""Revisión automática (por texto) del estándar de <proyecto>.

Uso (desde cualquier carpeta dentro del repo):
    python .claude/skills/nuevo-modulo-capas/scripts/revisar_modulo.py [Filtro ...]

Sin filtro revisa todo el repo. Con filtro (ej. "PositionsAdmin", "Position", "Category") solo
revisa archivos cuya ruta contenga alguno de los textos (sin distinguir mayúsculas).
Solo cubre lo verificable por búsqueda de texto; capas, DTOs y lógica en el lugar correcto se
revisan leyendo el código (ver references/checklist.md). Sale con código 1 si hay hallazgos.
"""
import re
import sys
from pathlib import Path

SKIP_DIRS = {"bin", "obj", ".git", "node_modules", "wwwroot", "Migrations"}


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in [Path.cwd(), *Path.cwd().parents, *here.parents]:
        if (p / "Domain").is_dir() and (p / "Web").is_dir() and (p / "Application").is_dir():
            return p
    sys.exit("No encontré la raíz del repo (carpetas Domain/, Application/, Web/).")


ROOT = repo_root()
FILTERS = [f.lower() for f in sys.argv[1:]]
findings = []


def files(subdir: str, pattern: str):
    base = ROOT / subdir
    if not base.is_dir():
        return
    for f in sorted(base.rglob(pattern)):
        rel = f.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if FILTERS and not any(x in str(rel).lower() for x in FILTERS):
            continue
        yield f, rel


def lines(f: Path):
    return f.read_text(encoding="utf-8-sig", errors="replace").splitlines()


def add(rule, rel, n, text):
    findings.append((rule, str(rel), n, text.strip()[:140]))


# 1. Vistas: etiquetas con DisplayNameFor en vez de <label asp-for>
for f, rel in files("Web/Views", "*.cshtml"):
    for n, l in enumerate(lines(f), 1):
        if "Html.DisplayNameFor" in l:
            add("Vista usa @Html.DisplayNameFor (usar <label asp-for>)", rel, n, l)

# 2. Controllers: acceso directo a AppDbContext o servicios instanciados con new
for f, rel in files("Web/Controllers", "*.cs"):
    for n, l in enumerate(lines(f), 1):
        if re.search(r"\bKpiContext\b", l):
            add("Controller usa AppDbContext directo (Controller → BD)", rel, n, l)
        if re.search(r"\bnew\s+\w+Service\s*\(", l):
            add("Controller instancia un servicio con new (usar DI)", rel, n, l)

# 3. Domain: setters públicos y constructor público sin parámetros
for f, rel in files("Domain", "*.cs"):
    src = lines(f)
    for n, l in enumerate(src, 1):
        if re.search(r"public\s+[\w<>\[\]?,\s]+\s+\w+\s*\{\s*get;\s*set;\s*\}", l):
            add("Entidad con setter público (usar private set + métodos)", rel, n, l)
        m = re.search(r"public\s+(\w+)\s*\(\s*\)", l)
        if m and m.group(1) == f.stem:
            add("Entidad con constructor público sin parámetros (debe ser private)", rel, n, l)

# 4. Application/Web: bloqueos síncronos y métodos async sin sufijo Async
for sub in ("Application", "Web"):
    for f, rel in files(sub, "*.cs"):
        for n, l in enumerate(lines(f), 1):
            if re.search(r"\)\.Result\b|\.Wait\(\)|GetAwaiter\(\)\.GetResult\(\)", l):
                add("Bloqueo síncrono (.Result/.Wait/GetResult)", rel, n, l)
            if re.search(r"\bSaveChanges\(\)", l):
                add("SaveChanges síncrono (usar SaveChangesAsync)", rel, n, l)
            if sub == "Application":
                m = re.search(r"public\s+async\s+Task(?:<.+>)?\s+(\w+)\s*\(", l)
                if m and not m.group(1).endswith("Async"):
                    add("Método async sin sufijo Async", rel, n, l)

# 5. Servicios no registrados en Program.cs
program = ROOT / "Web" / "Program.cs"
registered = program.read_text(encoding="utf-8-sig", errors="replace") if program.exists() else ""
for f, rel in files("Application/Services", "*.cs"):
    for n, l in enumerate(lines(f), 1):
        m = re.search(r"class\s+(\w+)\s*:\s*(I\w+)", l)
        if m:
            impl, iface = m.groups()
            if not re.search(rf"Add(Scoped|Transient|Singleton)<\s*{iface}\s*,\s*{impl}\s*>", registered):
                add(f"{impl} no está registrado en Web/Program.cs", rel, n, l)

# 6. Namespace que no corresponde al proyecto
for sub in ("Application", "Domain", "Infrastructure", "Web"):
    for f, rel in files(sub, "*.cs"):
        for n, l in enumerate(lines(f), 1):
            m = re.match(r"\s*namespace\s+([\w.]+)", l)
            if m and not m.group(1).startswith(sub):
                add(f"Namespace '{m.group(1)}' dentro del proyecto {sub}", rel, n, l)
            if m:
                break

alcance = ", ".join(sys.argv[1:]) or "todo el repo"
if not findings:
    print(f"Sin hallazgos en: {alcance}. (Revisa a mano lo que el script no cubre: references/checklist.md)")
    sys.exit(0)
print(f"{len(findings)} hallazgo(s) en: {alcance}\n")
last = None
for rule, rel, n, text in sorted(findings):
    loc = f"{rel}:{n}"
    if rule != last:
        print(f"## {rule}")
        last = rule
    print(f"  {loc}  |  {text}")
sys.exit(1)
